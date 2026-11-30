"""Tests for the converter tools (spec §17, phase 14): their output must be a file
`alert_redux.import` accepts."""

from __future__ import annotations

from pathlib import Path
import sys
from typing import Any

import pytest
import yaml
from homeassistant.core import HomeAssistant

from custom_components.alert_redux.const import DOMAIN

from .conftest import SetupAlerts, group_subentry

TOOLS = Path(__file__).parent.parent / "tools"
FIXTURES = Path(__file__).parent / "fixtures" / "converters"
sys.path.insert(0, str(TOOLS))

import _convert_common as common  # noqa: E402
import convert_alert  # noqa: E402
import convert_alert2  # noqa: E402


def _convert(module: Any, fixture: str, mapping: dict[str, Any] | None = None):
    data = common.load_yaml((FIXTURES / fixture).read_text())
    alerts, report = module.convert(data, common.GroupMap(mapping))
    return {a["name"]: a for a in alerts}, report


def test_alert_section() -> None:
    """The built-in alert's options become a state alert's."""
    alerts, report = _convert(convert_alert, "alert.yaml")
    garage = alerts["Garage door left open"]
    assert garage["kind"] == "state"
    assert garage["entity_id"] == "binary_sensor.garage_door"
    assert garage["reminder_schedule"] == [15, 30, 60]
    assert garage["notifier_groups"] == ["mobile_app_pixel", "family"]
    assert alerts["Freezer warm"]["reminder_schedule"] == [30]
    assert alerts["Freezer warm"]["acknowledgeable"] is False
    assert any("skip_first" in w for w in report.warnings)
    # The title is every notification's, as in the built-in alert.
    assert garage["title"] == garage["done_title"] == "Garage"
    assert "reminder_title" not in garage
    assert not any("title" in w for w in report.warnings)
    assert report.groups == {"mobile_app_pixel", "family"}


def test_skip_first_as_delay() -> None:
    """With the option, skip_first becomes a delay_on of the first repeat interval."""
    data = common.load_yaml((FIXTURES / "alert.yaml").read_text())
    alerts, report = convert_alert.convert(data, common.GroupMap(), skip_first_as_delay=True)
    garage = next(a for a in alerts if a["name"] == "Garage door left open")
    assert garage["delay_on"] == {"seconds": 900}
    assert any("became a delay_on of 15 minutes" in w for w in report.warnings)
    assert "delay_on" not in next(a for a in alerts if a["name"] == "Freezer warm")


def test_cli_skip_first_option(tmp_path: Path) -> None:
    """The command takes --skip-first-as-delay."""
    out = tmp_path / "out.yaml"
    source = str(FIXTURES / "alert.yaml")
    args = [source, "-o", str(out), "--skip-first-as-delay"]
    assert common.main(args, "x", convert_alert.convert, convert_alert.OPTIONS) == 0
    assert "delay_on" in out.read_text()


def test_alert_without_section_line_and_group_map() -> None:
    """The bare section works, and a group map renames or drops notifiers."""
    data = common.load_yaml(
        "a:\n  entity_id: light.x\n  repeat: 5\n  notifiers: [one, two]\n"
    )
    alerts, report = convert_alert.convert(
        data, common.GroupMap({"notify.one": "Phones", "two": []})
    )
    assert alerts[0]["notifier_groups"] == ["Phones"]
    assert report.groups == {"Phones"}


def test_alert_docs_examples() -> None:
    """The built-in alert's documentation examples convert as they should."""
    alerts, report = _convert(convert_alert, "alert_docs.yaml")
    assert len(alerts) == 8
    plant = alerts["Plant in office needs help"]
    assert plant["target_state"] == "problem"
    assert "state_attr('plant.plant_office', 'problem')" in plant["message"]
    # clear_notification isn't a message; skip_first false is nothing to report.
    assert "done_message" not in alerts["Garage is open (mobile)"]
    assert not any("freshwater" in w for w in report.warnings)
    assert sum("skip_first" in w for w in report.warnings) == 6
    assert alerts["The Garage Door is open"]["target_state"] == "open"


def test_alert_include_is_refused() -> None:
    """A section behind !include can't be followed."""
    data = common.load_yaml("alert: !include alert.yaml\n")
    with pytest.raises(ValueError, match="can't be followed"):
        convert_alert.convert(data, common.GroupMap())


def test_alert2_block() -> None:
    """Each Alert2 kind of alert becomes the matching kind."""
    alerts, report = _convert(convert_alert2, "alert2.yaml")
    door = alerts["House Door open"]
    assert door["kind"] == "state"
    assert door["priority"] == "warning"  # from the defaults
    assert door["delay_on"] == {"seconds": 120}
    assert door["message"] == "Open for {{ duration }}"
    assert door["reminder_schedule"] == [10, 60]
    assert door["notifier_groups"] == ["mobile_app_pixel"]

    leak = alerts["Water leak"]
    assert leak["kind"] == "template"
    assert leak["priority"] == "critical"
    assert leak["supersedes"] == [{"alert": "alert_redux.house_door_open"}]
    assert leak["throttle"] == [5, 30]

    assert alerts["House Temp high"]["kind"] == "threshold"
    assert alerts["House Temp high"]["entity_id"] == "sensor.temp"
    assert alerts["House Temp high"]["hysteresis"] == 2
    assert alerts["House Doorbell"]["kind"] == "trigger"
    assert alerts["Sys Cycle"]["kind"] == "on_off"
    assert alerts["House Reported"]["kind"] == "manual"
    assert alerts["House Reported"]["ends_by_itself"] is True
    assert "House Per door" not in alerts
    assert any("generator doors" in s for s in report.skipped)
    # The generator's body, as the settings of an Alert Redux generator.
    (suggestion,) = report.suggestions
    assert "generator doors" in suggestion
    assert "kind: template" in suggestion
    assert "template: '{{ true }}'" in suggestion
    assert "mobile_app_pixel" in suggestion
    assert "targets:" in suggestion
    assert any("early_start" in w for w in report.warnings)


def test_alert2_docs_examples() -> None:
    """Alert2's own README and Recipes examples convert as they should."""
    alerts, report = _convert(convert_alert2, "alert2_docs.yaml")
    assert len(alerts) == 20
    # YAML's `condition: true`, and a trigger alert with its condition.
    assert alerts["Test Always firing"]["template"] == "{{ true }}"
    assert alerts["Boiler Ignition failed"]["kind"] == "trigger"
    assert "trigger.to_state.state" in alerts["Boiler Ignition failed"]["condition"]
    # A split alert with only an on side (manual_off) follows its condition.
    assert alerts["Basement Possible fire"]["kind"] == "template"
    assert alerts["Laundry Done"]["off_triggers"][0]["to"] == "on"
    # Domains and names with spaces and capitals; supersession by those.
    assert "Garage Door Open for too long" in alerts
    # A template that only compares an entity's state is a state alert.
    garage = alerts["Garage Door Open for too long"]
    assert garage["kind"] == "state"
    assert garage["entity_id"] == "cover.garage_door"
    assert garage["target_state"] == "open"
    assert garage["delay_on"] == {"seconds": 600}
    # Alert2's title is every notification's.
    assert garage["title"] == garage["done_title"] == "[HA] Garage Door"
    assert not any("title" in w for w in report.warnings)
    assert alerts["Test Supersedes one"]["supersedes"] == [
        {"alert": "alert_redux.test_foo"}
    ]
    assert len(alerts["Test Supersedes both"]["supersedes"]) == 2
    # ack_required is a latching alert (spec §10), and isn't warned about.
    assert alerts["Test Leak valve"]["latching"] is True
    assert "latching" not in alerts["Test Foo"]
    assert not any("ack_required" in w for w in report.warnings)
    # Notifiers: the notify. prefix goes; templates and entities drop to the
    # default groups, not to nobody.
    assert alerts["Cam basement Motion while away"]["notifier_groups"] == [
        "telegram_1",
        "telegram_bot_x_y",
    ]
    assert "notifier_groups" in alerts["Test Foo"]
    templated = alerts["Test Templated notifier"]
    assert "notifier_groups" not in templated
    # A mobile app's "clear_notification" isn't sent as a message.
    assert "done_message" not in alerts["Front door Open too long"]
    assert any("clear_notification" in w for w in report.warnings)
    # Defaults' unsupported options are reported once, not for every alert.
    assert sum(w.startswith("defaults: data") for w in report.warnings) == 1
    assert any("tracked" in n for n in report.notes)
    # Generators: each read for its targets where it can be.
    by_generator = {s.split(":", 1)[0]: s for s in report.suggestions}
    assert "pattern: sensor.temp_*" in by_generator["generator low_temp"]
    assert "pattern: sensor*_battery_plus" in by_generator["generator low_bat"]
    assert "domains:\n        - sensor" in by_generator["generator low_temp"]
    assert "fixed alert" in by_generator["generator g1"]
    assert "template_alert" not in by_generator
    assert any("trigger alert can't be generated" in w for w in report.warnings)
    assert len(report.skipped) == 6


def test_alert2_single_alert_and_list() -> None:
    """A single alert, as the Alert Manager card shows it, converts, as does a list."""
    alerts, report = _convert(convert_alert2, "alert2_single.yaml")
    assert alerts["House Door open"]["priority"] == "notice"  # Alert2's default, low
    assert alerts["House Door open"]["latching"] is True  # ack_required
    assert alerts["House Door open"]["supersedes"] == [
        {"alert": "alert_redux.house_elsewhere"}
    ]
    assert any("elsewhere" in w for w in report.warnings)

    data = common.load_yaml("- {domain: a, name: x, condition: s.a}\n- {domain: b, name: x, condition: s.b}\n")
    listed, _ = convert_alert2.convert(data, common.GroupMap())
    assert [a["name"] for a in listed] == ["A X", "B X"]  # domain and name

    block = common.load_yaml("alert2:\n  - {domain: a, name: x, condition: s.a}\n")
    assert [a["name"] for a in convert_alert2.convert(block, common.GroupMap())[0]] == [
        "A X"
    ]  # an alert2: block that's a list

    named = common.load_yaml(
        "- {domain: a, name: x, friendly_name: Same, condition: s.a}\n"
        "- {domain: b, name: y, friendly_name: Same, condition: s.b}\n"
        "- {domain: c, name: z, friendly_name: '{{ 1 }}', condition: s.c}\n"
    )
    names = [a["name"] for a in convert_alert2.convert(named, common.GroupMap())[0]]
    assert names == ["A Same", "B Same", "C Z"]  # a clash, and a template


def test_alert2_store(tmp_path: Path) -> None:
    """Alert2's store, .storage/alert2.storage, converts: its form text is read
    as Alert2 reads it, and its internal alerts are left out (issue #40)."""
    alerts, report = _convert(convert_alert2, "alert2.storage")
    assert "Alert2 error" not in alerts
    assert any("internal alerts" in note for note in report.notes)
    assert any("Alert2's store" in note for note in report.notes)

    door = alerts["House Door open"]
    assert door["kind"] == "state"
    assert door["priority"] == "warning"  # the stored defaults
    assert door["notifier_groups"] == ["mobile_app_pixel", "telegram"]
    assert door["reminder_schedule"] == [10, 60]
    assert door["delay_on"] == {"seconds": 120}  # "120"
    assert door["latching"] is True  # "yes"
    assert door["message"] == "Open for {{ duration }}"
    assert "display_message" not in door  # "null"

    temp = alerts["Temperature high"]
    assert (temp["kind"], temp["maximum"], temp["hysteresis"]) == ("threshold", 28.5, 2)
    assert temp["throttle"] == [3, 60]
    assert temp["notifier_groups"] == ["telegram"]

    doorbell = alerts["House Doorbell"]
    assert doorbell["triggers"] == [
        {"trigger": "state", "entity_id": "binary_sensor.doorbell", "to": "on"}
    ]
    assert "notifier_groups" not in doorbell  # a template notifier is dropped

    leak = alerts["House Leak"]
    assert leak["supersedes"] == [{"alert": "alert_redux.house_door_open"}]
    assert leak["reminder_schedule"] == [5]
    assert any("manual_off 'maybe' dropped" in w for w in report.warnings)

    assert alerts["Sys Cycle"]["notifier_groups"] == []  # "null": nobody
    assert any("generator doors" in s for s in report.skipped)

    # The command reads the store's JSON too.
    out = tmp_path / "out.yaml"
    source = str(FIXTURES / "alert2.storage")
    assert common.main([source, "-o", str(out)], "x", convert_alert2.convert) == 0
    assert len(yaml.safe_load(out.read_text())["alerts"]) == 5


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("off", False),
        ("Enable", True),
        ("{{ true }}", "{{ true }}"),
        ("binary_sensor.x", "binary_sensor.x"),
    ],
)
def test_alert2_stored_conditions(value: str, expected: Any) -> None:
    """A stored condition is a template, unless it's plainly true or false."""
    assert convert_alert2._decode_text("condition", value) == expected


@pytest.mark.parametrize(
    ("store", "message"),
    [
        ({"key": "alert2.storage", "version": 1, "data": {"config": {}}}, "version 1"),
        ({"key": "alert2.storage", "version": 3, "data": {}}, "version 3"),
        ({"key": "alert2.storage", "version": 2, "data": {"alerts": []}}, "laid out"),
    ],
)
def test_alert2_store_other_layouts(store: dict[str, Any], message: str) -> None:
    """Only the store layout the converter was written for is read."""
    with pytest.raises(ValueError, match=message):
        convert_alert2.convert(store, common.GroupMap())


@pytest.mark.parametrize(
    ("template", "expected"),
    [
        ("{{ states('cover.g') == 'open' }}", ("cover.g", "open")),
        ('{{states("cover.g")=="open"}}', ("cover.g", "open")),
        ("{{ is_state('cover.g', 'open') }}", ("cover.g", "open")),
        ("{{ states('cover.g') != 'open' }}", None),
        ("{{ states('cover.g') == 'open' and is_state('a.b', 'on') }}", None),
        ("{{ states('cover.g') == states('cover.h') }}", None),
        ("{{ states(genElem) == 'open' }}", None),
    ],
)
def test_state_comparison(template: str, expected: Any) -> None:
    """Only a template that is just one comparison becomes a state alert."""
    assert convert_alert2._state_comparison(template) == expected


def test_alert2_rejects_other_input() -> None:
    """Something that isn't alerts is an error."""
    with pytest.raises(ValueError):
        convert_alert2.convert({"foo": 1}, common.GroupMap())


@pytest.mark.parametrize(
    ("module", "fixture"),
    [
        (convert_alert, "alert.yaml"),
        (convert_alert, "alert_docs.yaml"),
        (convert_alert2, "alert2.yaml"),
        (convert_alert2, "alert2_single.yaml"),
        (convert_alert2, "alert2_docs.yaml"),
        (convert_alert2, "alert2.storage"),
    ],
)
async def test_output_imports(
    hass: HomeAssistant, setup_alerts: SetupAlerts, module: Any, fixture: str
) -> None:
    """The import action accepts what the converters write."""
    data = common.load_yaml((FIXTURES / fixture).read_text())
    alerts, report = module.convert(data, common.GroupMap())
    await setup_alerts(*(group_subentry(name) for name in sorted(report.groups)))
    document = yaml.safe_load(yaml.safe_dump(common.envelope(alerts)))
    result = await hass.services.async_call(
        DOMAIN,
        "import",
        {"definitions": document, "dry_run": True},
        blocking=True,
        return_response=True,
    )
    assert len(result["created"]) == len(alerts)


def test_cli_writes_file_and_strict_fails(tmp_path: Path, capsys) -> None:
    """The command writes the file, and --strict refuses when there are warnings."""
    out = tmp_path / "out.yaml"
    source = str(FIXTURES / "alert.yaml")
    assert common.main([source, "-o", str(out)], "x", convert_alert.convert) == 0
    assert yaml.safe_load(out.read_text())["format"] == "alert_redux"
    out.unlink()
    assert common.main([source, "-o", str(out), "--strict"], "x", convert_alert.convert) == 1
    assert not out.exists()
    assert common.main([str(tmp_path / "missing.yaml")], "x", convert_alert.convert) == 2
