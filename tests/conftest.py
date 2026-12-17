"""Fixtures for alert_redux tests."""

from __future__ import annotations

from collections.abc import Awaitable, Callable
from typing import Any

import pytest
from homeassistant.core import HomeAssistant
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.alert_redux.const import (
    DOMAIN,
    SUBENTRY_ALERT,
    SUBENTRY_GENERATOR,
    SUBENTRY_NOTIFIER_GROUP,
)

from custom_components.alert_redux.phrases import Phrases, load_tables

pytest_plugins = "pytest_homeassistant_custom_component"

# The English phrases, for tests of functions that take them.
ENGLISH = Phrases("en", load_tables())


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations):
    """Enable custom integration loading for every test in this suite."""
    yield


def alert_subentry(
    title: str,
    /,
    subentry_id: str | None = None,
    **data: Any,
) -> dict[str, Any]:
    """Return subentry data for a manual alert, with the form's defaults."""
    return _subentry(
        title, subentry_id, {"kind": "manual", "user_dismissable": False, **data}
    )


def state_alert(
    title: str,
    /,
    entity_id: str,
    target_state: str = "on",
    subentry_id: str | None = None,
    **data: Any,
) -> dict[str, Any]:
    """Return subentry data for a state alert."""
    return _subentry(
        title,
        subentry_id,
        {"kind": "state", "entity_id": entity_id, "target_state": target_state, **data},
    )


def template_alert(
    title: str,
    /,
    template: str,
    subentry_id: str | None = None,
    **data: Any,
) -> dict[str, Any]:
    """Return subentry data for a template alert."""
    return _subentry(
        title, subentry_id, {"kind": "template", "template": template, **data}
    )


def threshold_alert(
    title: str,
    /,
    subentry_id: str | None = None,
    **data: Any,
) -> dict[str, Any]:
    """Return subentry data for a threshold alert."""
    return _subentry(title, subentry_id, {"kind": "threshold", "hysteresis": 0, **data})


def on_off_alert(
    title: str,
    /,
    subentry_id: str | None = None,
    **data: Any,
) -> dict[str, Any]:
    """Return subentry data for an on/off alert."""
    return _subentry(title, subentry_id, {"kind": "on_off", **data})


def trigger_alert(
    title: str,
    /,
    triggers: list[dict[str, Any]],
    subentry_id: str | None = None,
    **data: Any,
) -> dict[str, Any]:
    """Return subentry data for a trigger alert."""
    return _subentry(
        title, subentry_id, {"kind": "trigger", "triggers": triggers, **data}
    )


def event_alert(
    title: str,
    /,
    event_type: str,
    subentry_id: str | None = None,
    **data: Any,
) -> dict[str, Any]:
    """Return subentry data for a bus event alert."""
    return _subentry(
        title, subentry_id, {"kind": "event", "event_type": event_type, **data}
    )


def alert_state_alert(
    title: str,
    /,
    alert: str,
    states: list[str],
    subentry_id: str | None = None,
    **data: Any,
) -> dict[str, Any]:
    """Return subentry data for an alert state alert."""
    return _subentry(
        title,
        subentry_id,
        {"kind": "alert_state", "alert": alert, "alert_states": states, **data},
    )


def _subentry(
    title: str, subentry_id: str | None, data: dict[str, Any]
) -> dict[str, Any]:
    subentry: dict[str, Any] = {
        "title": title,
        "subentry_type": SUBENTRY_ALERT,
        "unique_id": None,
        "data": {"priority": "warning", "acknowledgeable": True, **data},
    }
    if subentry_id is not None:
        subentry["subentry_id"] = subentry_id
    return subentry


def generator_subentry(
    title: str,
    /,
    kind: str = "state",
    subentry_id: str | None = None,
    *,
    targets: dict[str, Any],
    **data: Any,
) -> dict[str, Any]:
    """Return subentry data for a generator (spec §12.3)."""
    subentry = _subentry(title, subentry_id, {"kind": kind, "targets": targets, **data})
    subentry["subentry_type"] = SUBENTRY_GENERATOR
    return subentry


SetupAlerts = Callable[..., Awaitable[MockConfigEntry]]


@pytest.fixture
def setup_alerts(hass: HomeAssistant) -> SetupAlerts:
    """Return a function that sets up the integration with the given alerts."""

    async def _setup(
        *subentries: dict[str, Any], options: dict[str, Any] | None = None
    ) -> MockConfigEntry:
        entry = MockConfigEntry(
            domain=DOMAIN,
            title="Alert Redux",
            subentries_data=list(subentries),
            options=options or {},
        )
        entry.add_to_hass(hass)
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()
        return entry

    return _setup


def group_subentry(
    title: str,
    subentry_id: str | None = None,
    *,
    entities: list[str] | None = None,
    actions: list[dict[str, Any]] | None = None,
    persistent: bool = False,
    loud: bool = False,
) -> dict[str, Any]:
    """Return subentry data for a notifier group."""
    subentry: dict[str, Any] = {
        "title": title,
        "subentry_type": SUBENTRY_NOTIFIER_GROUP,
        "unique_id": None,
        "data": {
            "loud": loud,
            "entities": entities or [],
            "actions": actions or [],
            "persistent": persistent,
        },
    }
    if subentry_id is not None:
        subentry["subentry_id"] = subentry_id
    return subentry
