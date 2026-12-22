"""Tests for Alert Redux's own text in a language (spec §12.5).

A pseudo-language stands in for a translation: every phrase is wrapped in
⟦…⟧ and its letters accented, and its Babel locale is Russian, so CLDR's units
and dates come out in Cyrillic. Anything Alert Redux writes in it that still has
plain English letters, once the phrases and the test's own data are taken out,
is English left behind.
"""

from __future__ import annotations

from collections.abc import Iterator, Mapping
from datetime import UTC, datetime, timedelta
import json
from pathlib import Path
import re
from typing import Any

import jinja2
from babel import Locale
from freezegun.api import FrozenDateTimeFactory
from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.util import dt as dt_util
import pytest
from pytest_homeassistant_custom_component.common import (
    async_fire_time_changed,
    async_mock_service,
)
import voluptuous as vol

from custom_components.alert_redux import config_flow
from custom_components.alert_redux.buttons import alert_buttons
from custom_components.alert_redux.const import DOMAIN, EndReason
from custom_components.alert_redux.model import ThrottleSummary
from custom_components.alert_redux.notifications import (
    REASON_DONE,
    REASON_ON,
    REASON_REMINDER,
    _Ended,
    _summary_line,
    default_message,
    throttle_summary_message,
)
from custom_components.alert_redux.phrases import (
    CARDS_SECTION,
    DATA_PHRASES,
    MESSAGES,
    PHRASES_DIR,
    PLURAL_CATEGORIES,
    PhraseBook,
    Phrases,
    async_setup_phrases,
    fill,
    language_chain,
    load_tables,
    merge_tables,
    resolve_language,
)
from custom_components.alert_redux.portable import Problem, _invalid

from .conftest import ENGLISH, SetupAlerts, alert_subentry, group_subentry

COMPONENT = Path(__file__).parent.parent / "custom_components" / "alert_redux"
TABLES = load_tables()
EN = TABLES["en"]
CARD_TABLES = load_tables(section=CARDS_SECTION)
EN_CARDS = CARD_TABLES["en"]
FRONTEND = Path(__file__).parent.parent / "frontend" / "src"
PSEUDO = "ru"

# ------------------------------------------------------------ pseudo-language

_ACCENTS = str.maketrans("aeiouyAEIOUYcnsz", "áéíóúýÁÉÍÓÚÝçñšž")
# What a pseudo-phrase keeps as it is: placeholders and Jinja.
_KEEP = re.compile(r"(\{\{.*?\}\}|\{%.*?%\}|\{\w+\})")


def _pseudo_text(text: str) -> str:
    parts = _KEEP.split(text)
    return (
        "⟦"
        + "".join(
            part if _KEEP.fullmatch(part) else part.translate(_ACCENTS)
            for part in parts
        )
        + "⟧"
    )


def pseudo(value: Any) -> Any:
    """Return a table with every phrase wrapped and accented."""
    if isinstance(value, Mapping):
        return {key: pseudo(item) for key, item in value.items()}
    return _pseudo_text(value)


def english_left(text: str, *data: str) -> list[str]:
    """Return the English words in a text, outside phrases and the data."""
    for item in sorted(data, key=len, reverse=True):
        text = text.replace(item, "")
    while (shorter := re.sub(r"⟦[^⟦⟧]*⟧", "", text)) != text:
        text = shorter
    return re.findall(r"[A-Za-z]{2,}", text)


PSEUDO_PHRASES = Phrases(PSEUDO, {PSEUDO: pseudo(EN), "en": EN})
NOW = datetime(2026, 3, 5, 18, 0, tzinfo=UTC)
NAME = "Back Door Open"


def _render(template: str, **variables: Any) -> str:
    return jinja2.Environment().from_string(template).render(**variables)


# ------------------------------------------------------------------- lookup


def test_language_chain() -> None:
    assert language_chain("pt-BR") == ["pt-BR", "pt", "en"]
    assert language_chain("it") == ["it", "en"]
    assert language_chain("en") == ["en"]
    assert language_chain("en-GB") == ["en-GB", "en"]


def test_resolve_language() -> None:
    """A language is written in only if it, or its base, has phrases."""
    available = ["en", "it", "pt"]
    assert resolve_language("it", available) == "it"
    assert resolve_language("pt-BR", available) == "pt-BR"
    assert resolve_language("de", available) == "en"
    assert resolve_language("en-GB", available) == "en-GB"
    assert resolve_language(None, available) == "en"


def test_fallback_one_phrase_at_a_time() -> None:
    """Each phrase falls back on its own: exact tag, base language, English."""
    tables = {
        "en": {
            "a": "A",
            "b": "B",
            "c": "C",
            "n": {"one": "1 x", "other": "{count} xs"},
        },
        "pt": {"b": "B-pt", "c": "C-pt", "n": {"other": "{count} pt"}},
        "pt-BR": {"c": "C-br"},
    }
    phrases = Phrases("pt-BR", tables)
    assert [phrases.text(key) for key in "abc"] == ["A", "B-pt", "C-br"]
    # pt's own forms replace English's, with "other" for any it doesn't have.
    assert phrases.plural("n", 1) == "1 pt"
    assert Phrases("en", tables).plural("n", 1) == "1 x"


def test_missing_phrase_is_its_key(caplog: pytest.LogCaptureFixture) -> None:
    assert Phrases("en", {"en": {}}).text("no.such") == "no.such"
    assert "No phrase no.such" in caplog.text


def test_fill() -> None:
    """Values aren't scanned again, and unknown placeholders stay."""
    assert fill("{a} and {b}", {"a": "{b}"}) == "{b} and {b}"
    assert fill("{{ name }} {x}", {"name": "N"}) == "{{ name }} {x}"


def test_plural_categories_from_cldr() -> None:
    tables = {
        "en": {"n": {"other": "{count} en"}},
        "pl": {
            "n": {
                "one": "{count} jeden",
                "few": "{count} kilka",
                "other": "{count} wiele",
            }
        },
    }
    phrases = Phrases("pl", tables)
    assert phrases.plural("n", 1) == "1 jeden"
    assert phrases.plural("n", 3) == "3 kilka"
    assert phrases.plural("n", 5) == "5 wiele"
    assert phrases.plural("n", 22) == "22 kilka"


def test_babel_formatting_in_english() -> None:
    """English output is what it was before phrases (spec §12.5)."""
    assert ENGLISH.duration(0) == "0 seconds"
    assert ENGLISH.duration(1) == "1 second"
    assert ENGLISH.duration(59) == "59 seconds"
    assert ENGLISH.duration(60) == "1 minute"
    assert ENGLISH.duration(3900) == "1 hour 5 minutes"
    assert ENGLISH.duration(90061) == "1 day 1 hour"
    assert ENGLISH.duration(3 * 86400 + 120) == "3 days 2 minutes"
    assert ENGLISH.ago(0.5) == "just now"
    assert ENGLISH.ago(720) == "12 minutes ago"
    when = datetime(2026, 12, 15, 14, 5)
    assert ENGLISH.clock(when) == "14:05"
    assert ENGLISH.clock(when, weekday=True) == "Tue 14:05"
    assert ENGLISH.date_time(when) == "Tue, Dec 15, 14:05"
    assert ENGLISH.and_list(["A"]) == "A"
    assert ENGLISH.and_list(["A", "B", "C"]) == "A, B, and C"


def test_babel_in_another_language() -> None:
    phrases = Phrases("it", {"en": EN})
    assert phrases.duration(3900) == "1 ora 5 minuti"
    assert phrases.and_list(["A", "B"]) == "A e B"
    assert phrases.clock(datetime(2026, 12, 15, 14, 5), weekday=True) == "mar 14:05"


def test_babel_gaps_never_fail() -> None:
    """Babel's data has gaps (spec §12.5); they give plain output, not errors."""

    class Broken:
        def __getattr__(self, name: str) -> Any:
            raise KeyError(name)

    phrases = Phrases("en", {"en": EN}, locale=Broken())  # type: ignore[arg-type]
    assert phrases.plural_category(1) == "one"
    assert phrases.duration(3900) == "1 hour 5 minutes"
    assert phrases.and_list(["A", "B"]) == "A, B"
    when = datetime(2026, 12, 15, 14, 5)
    assert phrases.clock(when) == "14:05"
    assert phrases.date_time(when) == "Tue 15 Dec 14:05"


# --------------------------------------------------------------- the files


def _leaves(value: Any, path: str = "") -> Iterator[tuple[str, Any]]:
    """Yield every phrase by key; a plural phrase is one leaf, a dict of forms."""
    if isinstance(value, Mapping) and not (
        value and set(value) <= set(PLURAL_CATEGORIES)
    ):
        for key, item in value.items():
            yield from _leaves(item, f"{path}.{key}" if path else key)
    else:
        yield path, value


_PLACEHOLDER = re.compile(r"\{(\w+)\}")


def _placeholders(phrase: Any) -> set[str]:
    forms = phrase.values() if isinstance(phrase, Mapping) else [phrase]
    return {name for form in forms for name in _PLACEHOLDER.findall(form)}


def check_table(
    language: str, table: Mapping[str, Any], source: Mapping[str, Any] = EN
) -> None:
    """A phrase table's rules (spec §12.5, decision D5): only English's keys,
    each with English's placeholders; plurals keyed by the language's own
    CLDR categories, with "other"; messages that are valid Jinja."""
    english = dict(_leaves(source))
    categories = set(Locale.parse(language, sep="-").plural_form.tags) | {"other"}
    environment = jinja2.Environment()
    for key, phrase in _leaves(table):
        assert key in english, f"{language}: {key} isn't in English"
        if key.startswith(f"{MESSAGES}."):
            assert isinstance(phrase, str), f"{language}: {key}"
            environment.parse(phrase)
            continue
        if isinstance(english[key], Mapping):
            assert isinstance(phrase, Mapping), f"{language}: {key} is a plural"
            assert "other" in phrase, f"{language}: {key} needs other"
            assert set(phrase) <= categories, f"{language}: {key}'s categories"
            # A form may leave the count out ("once"), but nothing else.
            wanted = _placeholders(english[key]) - {"count"}
            for form in phrase.values():
                assert set(_PLACEHOLDER.findall(form)) - {"count"} == wanted, (
                    f"{language}: {key}"
                )
        else:
            assert isinstance(phrase, str), f"{language}: {key} isn't a plural"
            assert _placeholders(phrase) == _placeholders(english[key]), (
                f"{language}: {key}"
            )


@pytest.mark.parametrize("language", sorted(TABLES))
def test_phrase_file(language: str) -> None:
    check_table(language, TABLES[language])


@pytest.mark.parametrize("language", sorted(CARD_TABLES))
def test_card_phrase_file(language: str) -> None:
    check_table(language, CARD_TABLES[language], EN_CARDS)


def test_phrase_file_sections() -> None:
    """Each file has one or both sections, and nothing else; English has both."""
    for path in PHRASES_DIR.glob("*.json"):
        data = json.loads(path.read_text(encoding="utf-8"))
        assert data and set(data) <= {"backend", "cards"}, path.name
    assert "en" in TABLES and "en" in CARD_TABLES


def test_italian_is_complete() -> None:
    """Italian is whole for now, as its translations/it.json is; a partial
    language is allowed, but this one shouldn't drift."""
    assert {key for key, _ in _leaves(TABLES["it"])} == {key for key, _ in _leaves(EN)}
    assert {key for key, _ in _leaves(CARD_TABLES["it"])} == {
        key for key, _ in _leaves(EN_CARDS)
    }


def test_checks_catch_mistakes() -> None:
    with pytest.raises(AssertionError, match="isn't in English"):
        check_table("it", {"logbook": {"nope": "x"}})
    with pytest.raises(AssertionError, match="logbook.snoozed"):
        check_table("it", {"logbook": {"snoozed": "Posticipato"}})
    with pytest.raises(AssertionError, match="categories"):
        check_table(
            "it", {"forms": {"more_targets": {"few": "{count}", "other": "{count}"}}}
        )
    with pytest.raises(jinja2.TemplateSyntaxError):
        check_table("it", {"messages": {"on": "{{ name }"}})
    check_table(PSEUDO, pseudo(EN))


# Code that builds keys, and the phrases under each such prefix.
_DYNAMIC = (
    "messages.",
    "logbook.",
    "throttling.stopped",
    "import.subject.",
    "import.problem.",
    "import.detail.",
)
_USE = re.compile(r"\.(?:text|plural|message|has)\(\s*f?\"([a-z_.{}]+)\"", re.MULTILINE)


def test_phrases_used_exist_and_are_used() -> None:
    """Every phrase the code names exists in English, and every English phrase
    is named, or under a prefix the code builds keys from."""
    used: set[str] = set()
    literals: set[str] = set()
    for path in COMPONENT.rglob("*.py"):
        code = path.read_text()
        used.update(_USE.findall(code))
        literals.update(re.findall(r"\"([a-z_]+(?:\.[a-z_]+)+)\"", code))
    keys = {key for key, _ in _leaves(EN)}
    for key in used:
        if "{" in key:
            continue
        name = key if key in keys else f"{MESSAGES}.{key}"
        assert name in keys, key
    messages = {
        key.removeprefix(f"{MESSAGES}.") for key in keys if key.startswith(MESSAGES)
    }
    for key in keys:
        assert (
            key in used
            or key in literals
            or key.startswith(_DYNAMIC)
            or key.removeprefix(f"{MESSAGES}.") in messages
        ), f"{key} isn't used"


_CARD_KEY = re.compile(r"[\"`]([a-z_]+(?:\.(?:[a-z_]|\$\{\w+\})+)+)[\"`]")


def test_card_phrases_used_exist_and_are_used() -> None:
    """Every phrase the cards' source names exists in English, and every English
    phrase is named. A key with a ${...} in it stands for any that fit."""
    keys = {key for key, _ in _leaves(EN_CARDS)}
    used: set[str] = set()
    for path in FRONTEND.glob("*.ts"):
        for named in _CARD_KEY.findall(path.read_text(encoding="utf-8")):
            if named.split(".")[0] not in EN_CARDS:
                continue  # A file name, or one of Home Assistant's keys.
            pattern = re.compile(
                "[a-z_]+".join(re.escape(p) for p in re.split(r"\$\{\w+\}", named))
            )
            found = {key for key in keys if pattern.fullmatch(key)}
            assert found, f"{path.name}: {named} isn't in English"
            # settings.${key} fits every key there, so it can't show one is used.
            if not named.endswith(".${key}"):
                used |= found
            else:
                used |= {
                    f"{named.split('.')[0]}.{word}"
                    for word in re.findall(r'"([a-z_]+)"', path.read_text("utf-8"))
                }
    assert not keys - used, "not used"


# ------------------------------------------------------------- for the cards


def test_merge_tables() -> None:
    """The cards' phrases come whole, laid over English one phrase at a time."""
    tables = {
        "en": {"a": "A", "s": {"b": "B", "c": "C"}, "n": {"one": "1", "other": "x"}},
        "pt": {"s": {"b": "B-pt", "c": "C-pt"}, "n": {"other": "pt"}},
        "pt-BR": {"s": {"c": "C-br"}},
    }
    assert merge_tables("pt-BR", tables) == {
        "a": "A",
        "s": {"b": "B-pt", "c": "C-br"},
        "n": {"other": "pt"},
    }
    assert merge_tables("en", tables) == tables["en"]
    # Phrases of the wrong shape don't replace English's.
    wrong = {**tables, "it": {"a": {"x": "y"}, "s": "S", "n": {"one": "uno"}}}
    assert merge_tables("it", wrong) == tables["en"]
    wrong["it"] = {"n": "enne", "a": {"other": "y"}}
    assert merge_tables("it", wrong) == tables["en"]


def test_pseudo_merges_whole() -> None:
    assert merge_tables(PSEUDO, {"en": EN_CARDS, PSEUDO: pseudo(EN_CARDS)}) == pseudo(
        EN_CARDS
    )


# --------------------------------------------------- pseudo: what's written


@pytest.mark.parametrize(
    ("reason", "end_reason", "latched"),
    [
        (REASON_ON, None, False),
        (REASON_REMINDER, None, False),
        (REASON_REMINDER, None, True),
        (REASON_DONE, EndReason.RESOLVED, False),
        (REASON_DONE, EndReason.RESOLVED, True),
        (REASON_DONE, EndReason.NO_DATA, False),
        (REASON_DONE, EndReason.NO_DATA, True),
        (REASON_DONE, EndReason.DISABLED, False),
        (REASON_DONE, EndReason.DISABLED, True),
    ],
)
def test_pseudo_default_messages(
    reason: str, end_reason: str | None, latched: bool
) -> None:
    template = default_message(PSEUDO_PHRASES, reason, end_reason, latched=latched)
    text = _render(
        template, name=NAME, duration=PSEUDO_PHRASES.duration(3900), fire_count=3
    )
    assert "1 час 5 минут" in text or reason == REASON_ON
    assert not english_left(text, NAME), text


@pytest.mark.parametrize("held", [0, 1, 7])
@pytest.mark.parametrize("firing", [True, False])
@pytest.mark.parametrize("duration", [None, 40.0])
@pytest.mark.parametrize(
    "end_reason", [EndReason.RESOLVED, EndReason.NO_DATA, EndReason.DISABLED]
)
def test_pseudo_throttle_summary(
    held: int, firing: bool, duration: float | None, end_reason: str
) -> None:
    summary = ThrottleSummary(
        held_fires=held,
        last_held=NOW - timedelta(minutes=12) if held else None,
        ended=NOW - timedelta(minutes=3),
        duration_seconds=duration,
        end_reason=end_reason,
    )
    text = throttle_summary_message(PSEUDO_PHRASES, summary, NOW, firing=firing)
    assert not english_left(text), text


@pytest.mark.parametrize("times", [1, 2, 5, 21])
@pytest.mark.parametrize("known", [True, False])
def test_pseudo_quiet_hours_lines(times: int, known: bool) -> None:
    row = _Ended(
        NAME,
        NOW - timedelta(days=1) if known else None,
        NOW - timedelta(minutes=5) if known else None,
        seconds=600,
        times=times,
    )
    text = _summary_line(PSEUDO_PHRASES, row, NOW)
    assert not english_left(text, NAME), text


def test_pseudo_buttons() -> None:
    buttons = alert_buttons(
        PSEUDO_PHRASES, "01X", [], acknowledgeable=True, snooze=timedelta(hours=1)
    )
    for button in buttons:
        assert not english_left(button.title), button.title
    assert "1 час" in buttons[1].title


@pytest.mark.parametrize(
    "problem",
    [
        Problem("invalid_file", "file", detail="expected dict"),
        Problem("invalid_definition", "alert", "#1", detail_key="name_required"),
        Problem("invalid_definition", "alert", NAME, detail_key="id_not_text"),
        Problem(
            "invalid_definition",
            "generator",
            NAME,
            detail_key="kind",
            detail_values={"kinds": "manual, state"},
        ),
        Problem("duplicate_in_file", "alert", NAME),
        Problem("duplicate_in_file", "alert", NAME, phrase="duplicate_id"),
        Problem("exists", "alert", NAME),
        Problem("id_in_use", "alert", NAME),
        Problem("name_exists", "generator", NAME),
        Problem("kind_changed", "alert", NAME),
        Problem("entity_id_clash", "alert", NAME, "alert_redux.x"),
        Problem("unknown_group", "alert", NAME, "Loud"),
        Problem("unknown_generator", "generator", NAME, "Other"),
        *(
            Problem("invalid_definition", "alert", NAME, detail_key=key)
            for key in EN["import"]["detail"]
            if key not in ("name_required", "id_not_text", "kind", "duration_units")
        ),
    ],
)
def test_pseudo_import_problems(problem: Problem) -> None:
    text = problem.describe(PSEUDO_PHRASES)
    # The code stays, as data; so do names and voluptuous's own text.
    assert f"[{problem.code}]" in text
    data = [problem.code, problem.name or "", problem.detail or "", "manual", "state"]
    assert not english_left(text, *data), text


def test_own_schema_errors_are_phrases() -> None:
    """Our validators' errors carry their phrase, and the path, in any
    language; voluptuous's own stay as they are."""

    def finite(value: Any) -> Any:
        raise _invalid("finite")

    try:
        vol.Schema({"x": [finite]})({"x": [1]})
    except vol.Invalid as err:
        problem = Problem.invalid("invalid_definition", "alert", NAME, err)
    assert problem.detail_key == "finite"
    # The path is voluptuous's, whose wording varies by version.
    path = problem.detail
    assert path and "x" in path
    assert problem.describe(ENGLISH) == (
        f"alert 'Back Door Open': It isn't valid (expected a finite number {path})."
        " [invalid_definition]"
    )
    pseudo_text = problem.describe(PSEUDO_PHRASES)
    assert not english_left(pseudo_text, NAME, "invalid_definition", path)


def test_duration_units_detail() -> None:
    problem = Problem(
        "invalid_definition",
        "alert",
        NAME,
        detail_key="duration_units",
        detail_values={"units": "days, hours"},
    )
    assert "a duration's units are days, hours" in problem.describe(ENGLISH)


# ------------------------------------------------- pseudo: in Home Assistant


@pytest.fixture
async def pseudo_book(hass: HomeAssistant) -> PhraseBook:
    """Add the pseudo-language to the phrase files, as if it were shipped."""
    book = await async_setup_phrases(hass)
    book.tables[PSEUDO] = pseudo(EN)
    return book


DOOR = "alert_redux.back_door_open"
PHONE = group_subentry(
    "Phones", "phones", actions=[{"action": "notify.mobile_app_phone"}]
)


async def _call(hass: HomeAssistant, service: str, **data: Any) -> None:
    await hass.services.async_call(
        DOMAIN, service, {"entity_id": DOOR, **data}, blocking=True
    )
    await hass.async_block_till_done()


def _texts(calls: list[ServiceCall]) -> list[str]:
    texts = []
    for call in calls:
        texts += [call.data["message"], call.data.get("title", "")]
        texts += [
            action["title"] for action in call.data.get("data", {}).get("actions", [])
        ]
    return texts


async def test_pseudo_language_option(
    hass: HomeAssistant,
    pseudo_book: PhraseBook,
    setup_alerts: SetupAlerts,
    freezer: FrozenDateTimeFactory,
) -> None:
    """With the option set, everything the alert writes is in the language,
    and the card's message follows a change of language at once."""
    calls = async_mock_service(hass, "notify", "mobile_app_phone")
    entry = await setup_alerts(
        alert_subentry(NAME, throttle=[1, 10]),
        PHONE,
        options={"default_groups": ["phones"], "language": PSEUDO},
    )
    assert hass.data[DOMAIN][DATA_PHRASES].current.language == PSEUDO
    await _call(hass, "fire")
    freezer.tick(timedelta(minutes=10))
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    await _call(hass, "dismiss")
    await _call(hass, "fire")
    await _call(hass, "dismiss")
    freezer.tick(timedelta(minutes=11))
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    await _call(hass, "fire")
    texts = _texts(calls)
    # On, reminder, done, throttling's start and summary, and on again.
    assert len(calls) == 6, texts
    for text in texts:
        assert not english_left(text, NAME), text
    state = hass.states.get(DOOR)
    assert state.attributes["message"].startswith("⟦")

    # Back to Home Assistant's language, English: the card's message follows.
    hass.config_entries.async_update_entry(
        entry, options={**entry.options, "language": None}
    )
    await hass.async_block_till_done()
    assert hass.states.get(DOOR).attributes["message"] == f"{NAME} is firing."

    # Home Assistant's language changes: Alert Redux follows it.
    await hass.config.async_update(language=PSEUDO)
    await hass.async_block_till_done()
    assert hass.states.get(DOOR).attributes["message"].startswith("⟦")
    await hass.config.async_update(language="de")
    await hass.async_block_till_done()
    # No German phrases: English, not English sentences with German dates.
    assert hass.data[DOMAIN][DATA_PHRASES].current.language == "en"
    assert hass.states.get(DOOR).attributes["message"] == f"{NAME} is firing."


async def test_pseudo_fallback_group_name(
    hass: HomeAssistant, pseudo_book: PhraseBook, setup_alerts: SetupAlerts
) -> None:
    """The built-in fallback's name is the language's (spec §9.1)."""
    await setup_alerts(alert_subentry(NAME), options={"language": PSEUDO})
    groups = hass.states.get(DOOR).attributes["notifier_groups"]
    assert groups == [pseudo(EN)["notifications"]["fallback_group"]]


async def test_pseudo_forms_and_logbook(
    hass: HomeAssistant, pseudo_book: PhraseBook, setup_alerts: SetupAlerts
) -> None:
    """The forms' placeholders and the logbook are in the language too."""
    await setup_alerts(alert_subentry(NAME), options={"language": PSEUDO})
    for names, key in (
        ([], "forms.alert_referrers"),
        (["A", "B"], "forms.alert_referrers"),
        (["A"], "forms.generator_referrers"),
    ):
        text = config_flow._referrers_text(hass, names, key)
        assert not english_left(text), text

    from custom_components.alert_redux.logbook import async_describe_events

    found: dict[str, Any] = {}
    async_describe_events(
        hass, lambda _d, event, describe: found.setdefault(event, describe)
    )
    until = (dt_util.now() + timedelta(days=2)).isoformat()
    for event, describe in found.items():
        row = describe(
            type(
                "Event",
                (),
                {
                    "data": {
                        "entity_id": DOOR,
                        "name": NAME,
                        "snoozed_until": until,
                        "disabled_until": until,
                        "superseded_by": [DOOR],
                        "missing_inputs": ["sensor.a", "sensor.b"],
                    }
                },
            )()
        )
        assert not english_left(row["message"], NAME, "sensor.a", "sensor.b"), (
            event,
            row["message"],
        )
