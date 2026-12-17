"""Checks on the translation strings."""

from __future__ import annotations

import json
from pathlib import Path
import re

import pytest

COMPONENT = Path(__file__).parent.parent / "custom_components" / "alert_redux"
# The frontend reads translations as ICU messages, where braces are placeholders:
# anything else in braces (such as template syntax) shows as a translation error.
PLACEHOLDER = re.compile(r"\{[a-z_]+\}")


def _strings(value, path=""):
    if isinstance(value, dict):
        for key, item in value.items():
            yield from _strings(item, f"{path}.{key}" if path else key)
    elif isinstance(value, str):
        yield path, value


@pytest.mark.parametrize(
    "name", ["strings.json", "translations/en.json", "translations/it.json"]
)
def test_braces_are_placeholders(name: str) -> None:
    data = json.loads((COMPONENT / name).read_text())
    for path, text in _strings(data):
        remainder = PLACEHOLDER.sub("", text)
        assert "{" not in remainder and "}" not in remainder, f"{name}: {path}"


# Home Assistant's common strings, as they're resolved in translations/en.json.
COMMON = {
    "common::config_flow::abort::single_instance_allowed": (
        "Already configured. Only a single configuration possible."
    ),
    "common::config_flow::abort::reconfigure_successful": (
        "Re-configuration was successful"
    ),
}
REFERENCE = re.compile(r"\[%key:([a-z_:]+)%\]")


def resolve(strings: dict) -> dict:
    """Return strings.json with its references resolved, as en.json should be."""

    def lookup(key: str) -> str:
        if key in COMMON:
            return COMMON[key]
        value = strings
        for part in key.removeprefix("component::alert_redux::").split("::"):
            value = value[part]
        return REFERENCE.sub(lambda match: lookup(match.group(1)), value)

    def walk(value):
        if isinstance(value, dict):
            return {key: walk(item) for key, item in value.items()}
        return REFERENCE.sub(lambda match: lookup(match.group(1)), value)

    return walk(strings)


def test_en_matches_strings() -> None:
    strings = json.loads((COMPONENT / "strings.json").read_text())
    en = json.loads((COMPONENT / "translations" / "en.json").read_text())
    assert en == resolve(strings)


def _structure(value, path=""):
    """Return every key path, and each string's placeholders."""
    if isinstance(value, dict):
        for key, item in value.items():
            yield from _structure(item, f"{path}.{key}" if path else key)
    else:
        yield path, sorted(PLACEHOLDER.findall(value))


@pytest.mark.parametrize(
    "language",
    sorted(
        path.stem
        for path in (COMPONENT / "translations").glob("*.json")
        if path.stem != "en"
    ),
)
def test_translation_matches_en(language: str) -> None:
    """A translation has no strings en.json doesn't, each with the same
    placeholders (spec §12.5). It may leave strings out: they fall back to
    English. A string whose meaning changes in English is updated or deleted
    in each translation in the same change."""
    en_json = json.loads((COMPONENT / "translations" / "en.json").read_text())
    en = dict(_structure(en_json))
    other = json.loads((COMPONENT / "translations" / f"{language}.json").read_text())
    for path, placeholders in _structure(other):
        assert path in en, f"{language}: {path} isn't in English"
        assert placeholders == en[path], f"{language}: {path}"


def test_italian_is_complete() -> None:
    """Italian is whole for now; a partial translation is allowed, but this one
    shouldn't drift."""
    en = json.loads((COMPONENT / "translations" / "en.json").read_text())
    it = json.loads((COMPONENT / "translations" / "it.json").read_text())
    assert {path for path, _ in _structure(it)} == {path for path, _ in _structure(en)}
