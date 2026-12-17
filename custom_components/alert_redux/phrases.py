"""Alert Redux's own text in a language: phrase files and Babel (spec §12.5).

Everything Alert Redux writes itself (the default messages, `duration`, the
throttling and quiet-hours summaries, notification buttons, the logbook, and so
on) comes from `phrases/<language>.json`, not from code. A language's file can
be partial: each phrase falls back on its own, from the exact language tag
(`pt-BR`) to its base language (`pt`) to English, so a missing phrase is never
an error, a raw key, or a blank.

What isn't a sentence comes from CLDR through Babel: plural categories, the
units of a duration, "and" lists, and clock times (always 24-hour, whatever the
language: the server can't know a reader's preference). Babel reads a
language's data from disk the first time it's used, so a language is loaded in
the executor (async_load_language) before it's used.

Voice stays English (spec §14.1): speech uses the English phrases.

Phrases is HA-free; the loading at the bottom isn't.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable, Mapping
from datetime import datetime
import json
import logging
from pathlib import Path
import re
from typing import Any

from babel import Locale, UnknownLocaleError
from babel.dates import format_skeleton, get_datetime_format
from babel.lists import format_list
from babel.units import format_unit

from homeassistant.core import HomeAssistant
from homeassistant.helpers.translation import async_get_translations

from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)

PHRASES_DIR = Path(__file__).parent / "phrases"
SOURCE_LANGUAGE = "en"
SECTION = "backend"
# The section of default messages, which are Jinja templates, not phrases with
# {placeholders}.
MESSAGES = "messages"
# CLDR's plural categories. A plural phrase is an object keyed by the ones its
# language uses; "other" is required.
PLURAL_CATEGORIES = ("zero", "one", "two", "few", "many", "other")

_PLACEHOLDER = re.compile(r"\{(\w+)\}")

type Table = Mapping[str, Any]


def language_chain(language: str) -> list[str]:
    """Return where a language's phrases come from, most specific first.

    E.g. "pt-BR" gives ["pt-BR", "pt", "en"].
    """
    chain = [language]
    if "-" in language:
        chain.append(language.split("-", 1)[0])
    if SOURCE_LANGUAGE not in chain:
        chain.append(SOURCE_LANGUAGE)
    return chain


def resolve_language(wanted: str | None, available: Iterable[str]) -> str:
    """Return the language to write in: the wanted one if it, or its base
    language, has a phrase file, and English otherwise.

    A language without phrases of its own would get English sentences with,
    say, German units and dates in them.
    """
    available = set(available)
    if wanted and any(lang in available for lang in (wanted, wanted.split("-", 1)[0])):
        return wanted
    return SOURCE_LANGUAGE


def load_tables(directory: Path = PHRASES_DIR) -> dict[str, Table]:
    """Read every phrase file, by language. Blocking: run it in the executor.

    A file that can't be read is logged and left out.
    """
    tables: dict[str, Table] = {}
    for path in sorted(directory.glob("*.json")):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as err:
            _LOGGER.error("Can't read the phrase file %s: %s", path.name, err)
            continue
        if isinstance(data, dict) and isinstance(data.get(SECTION), dict):
            tables[path.stem] = data[SECTION]
    return tables


def babel_locale(language: str) -> Locale:
    """Return Babel's locale for a language tag, falling back as phrases do."""
    for tag in language_chain(language):
        try:
            return Locale.parse(tag, sep="-")
        except (ValueError, UnknownLocaleError):
            continue
    return Locale.parse(SOURCE_LANGUAGE)


def language_name(language: str) -> str:
    """Return a language's name in itself, e.g. "italiano"; the tag if unknown.

    Loads Babel's data for the language, so call it in the executor.
    """
    try:
        return Locale.parse(language, sep="-").get_display_name() or language
    except (ValueError, UnknownLocaleError):
        return language


def fill(phrase: str, values: Mapping[str, Any]) -> str:
    """Put values into a phrase's {placeholders}. One without a value stays.

    Values aren't scanned again, so a value can contain braces.
    """
    return _PLACEHOLDER.sub(
        lambda match: str(values[match[1]]) if match[1] in values else match[0],
        phrase,
    )


def _find(table: Table, key: str) -> Any:
    node: Any = table
    for part in key.split("."):
        if not isinstance(node, Mapping) or part not in node:
            return None
        node = node[part]
    return node


class Phrases:
    """A language's phrases, with English beneath, and Babel's formatting.

    tables holds every language's phrases (as load_tables returns them); the
    ones in language's chain are used. locale overrides the Babel locale (the
    tests' pseudo-language uses one).
    """

    def __init__(
        self,
        language: str,
        tables: Mapping[str, Table],
        *,
        locale: Locale | None = None,
        extra: Mapping[str, str] | None = None,
    ) -> None:
        """Initialize; extra adds phrases from elsewhere (HA's translations)."""
        self.language = language
        self._chain = [tables[tag] for tag in language_chain(language) if tag in tables]
        self.locale = locale or babel_locale(language)
        self._extra = dict(extra or {})

    # Lookup.

    def _lookup(self, key: str, accept: Callable[[Any], bool]) -> Any:
        for table in self._chain:
            found = _find(table, key)
            if found is not None and accept(found):
                return found
        return None

    def has(self, key: str) -> bool:
        """Return whether any language in the chain has a phrase."""
        return self._lookup(key, lambda found: True) is not None

    def text(self, key: str, /, **values: Any) -> str:
        """Return a phrase with its placeholders filled in.

        A phrase that's missing everywhere (a bug) gives its key, logged.
        """
        phrase = self._lookup(key, lambda found: isinstance(found, str))
        if phrase is None:
            _LOGGER.error("No phrase %s", key)
            return key
        return fill(phrase, values)

    def plural(self, key: str, count: int, /, **values: Any) -> str:
        """Return the form of a plural phrase for a count, filled in; {count} is
        the count.

        A language's phrase without the form, or without "other", is skipped
        for the next language's.
        """
        category = self.plural_category(count)
        phrase = None
        for table in self._chain:
            found = _find(table, key)
            if isinstance(found, Mapping):
                form = found.get(category) or found.get("other")
                if isinstance(form, str):
                    phrase = form
                    break
            elif isinstance(found, str):
                phrase = found
                break
        if phrase is None:
            _LOGGER.error("No phrase %s", key)
            return key
        return fill(phrase, {"count": count, **values})

    def message(self, name: str) -> str:
        """Return a default message template (Jinja)."""
        return self.text(f"{MESSAGES}.{name}")

    def extra(self, key: str, default: str) -> str:
        """Return a phrase taken from HA's translations, or the default."""
        return self._extra.get(key) or default

    # Babel.

    def plural_category(self, count: int) -> str:
        """Return the language's CLDR plural category for a count."""
        try:
            return self.locale.plural_form(count)
        except Exception:  # noqa: BLE001 - Babel's data has gaps; never fail on it.
            return "one" if count == 1 else "other"

    def duration(self, seconds: float) -> str:
        """Return a duration as text, e.g. "1 hour 5 minutes".

        Seconds under a minute; otherwise the largest two of days, hours, and
        minutes that aren't zero.
        """
        seconds = int(seconds)
        if seconds < 60:
            return self._unit(seconds, "second")
        minutes = seconds // 60
        hours, minutes = divmod(minutes, 60)
        days, hours = divmod(hours, 24)
        parts = [
            self._unit(amount, unit)
            for amount, unit in ((days, "day"), (hours, "hour"), (minutes, "minute"))
            if amount
        ][:2]
        if len(parts) == 1:
            return parts[0]
        return self.text("time.two_units", larger=parts[0], smaller=parts[1])

    def _unit(self, amount: int, unit: str) -> str:
        try:
            return format_unit(
                amount, f"duration-{unit}", length="long", locale=self.locale
            )
        except Exception:  # noqa: BLE001 - Babel's data has gaps; never fail on it.
            return f"{amount} {unit}" if amount == 1 else f"{amount} {unit}s"

    def ago(self, seconds: float) -> str:
        """Return how long ago something was, e.g. "12 minutes ago"."""
        if seconds < 1:
            return self.text("time.just_now")
        return self.text("time.ago", duration=self.duration(seconds))

    def and_list(self, items: Iterable[str]) -> str:
        """Return items as a list joined with the language's "and"."""
        items = list(items)
        try:
            return format_list(items, style="standard", locale=self.locale)
        except Exception:  # noqa: BLE001 - Babel's data has gaps; never fail on it.
            return ", ".join(items)

    def clock(self, when: datetime, *, weekday: bool = False) -> str:
        """Return a local time as a 24-hour clock, e.g. "14:05", or with the
        weekday, "Tue 14:05"."""
        skeleton = "EHm" if weekday else "Hm"
        try:
            return format_skeleton(skeleton, when, locale=self.locale)
        except Exception:  # noqa: BLE001 - Babel's data has gaps; never fail on it.
            return when.strftime("%a %H:%M" if weekday else "%H:%M")

    def date_time(self, when: datetime) -> str:
        """Return a local time with its date, e.g. "Tue, Dec 15, 14:05"."""
        try:
            date = format_skeleton("MMMEd", when, locale=self.locale)
            pattern = str(get_datetime_format("short", locale=self.locale))
        except Exception:  # noqa: BLE001 - Babel's data has gaps; never fail on it.
            return when.strftime("%a %d %b %H:%M")
        return pattern.replace("{1}", date).replace("{0}", self.clock(when))

    def warm_up(self) -> None:
        """Use each of Babel's formatters once, so the language's data is read
        now (in the executor), not later in the event loop."""
        now = datetime(2000, 1, 3, 12, 34)
        self.plural_category(2)
        self.duration(90061)
        self.and_list(["a", "b", "c"])
        self.date_time(now)
        self.clock(now, weekday=True)


# Home Assistant.

DATA_PHRASES = "phrases"
_EXTRA_CATEGORIES = ("selector", "config_subentries")


class PhraseBook:
    """Every phrase file, and the language Alert Redux writes in, in hass.data.

    english is for what stays English (voice, the import action's response);
    current is the language chosen (spec §12.5).
    """

    def __init__(self, tables: Mapping[str, Table]) -> None:
        """Initialize with the tables; current is English until a language is set."""
        self.tables = dict(tables)
        self.english = Phrases(SOURCE_LANGUAGE, self.tables)
        self.current = self.english

    @property
    def languages(self) -> list[str]:
        """Return the languages that have a phrase file."""
        return sorted(self.tables)

    async def async_set_language(self, hass: HomeAssistant, wanted: str | None) -> bool:
        """Write in a language from now on, or English if it has no phrases.

        Returns whether the language changed.
        """
        language = resolve_language(wanted, self.tables)
        if language == self.current.language:
            return False
        self.current = await async_load_language(hass, language, self.tables)
        return True


async def async_load_language(
    hass: HomeAssistant, language: str, tables: Mapping[str, Table]
) -> Phrases:
    """Return a language's phrases, with Babel's data and the phrases taken from
    HA's own translations (the priority names, the flows' error texts) loaded."""
    extra: dict[str, str] = {}
    prefix = f"component.{DOMAIN}."
    for category in _EXTRA_CATEGORIES:
        translations = await async_get_translations(hass, language, category, {DOMAIN})
        extra.update(
            {key.removeprefix(prefix): value for key, value in translations.items()}
        )

    def _load() -> Phrases:
        phrases = Phrases(language, tables, extra=extra)
        phrases.warm_up()
        return phrases

    return await hass.async_add_executor_job(_load)


async def async_setup_phrases(hass: HomeAssistant) -> PhraseBook:
    """Load the phrase files once, and English, into hass.data."""
    data = hass.data.setdefault(DOMAIN, {})
    if (book := data.get(DATA_PHRASES)) is None:
        tables = await hass.async_add_executor_job(load_tables)
        book = data[DATA_PHRASES] = PhraseBook(tables)
        book.english = book.current = await async_load_language(
            hass, SOURCE_LANGUAGE, tables
        )
    return book


def get_phrases(hass: HomeAssistant) -> Phrases:
    """Return the phrases in the language Alert Redux writes in."""
    return hass.data[DOMAIN][DATA_PHRASES].current


def get_english(hass: HomeAssistant) -> Phrases:
    """Return the English phrases."""
    return hass.data[DOMAIN][DATA_PHRASES].english
