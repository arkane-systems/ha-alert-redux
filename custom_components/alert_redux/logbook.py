"""Describe Alert Redux events in the logbook (spec §11.4).

The logbook already shows every state change of an alert, with its translated
state and the user who caused it. So only the events that say more than a state
change can get a row of their own; describing the others (fired, acked, unacked,
enabled, ended) would show each of those changes twice. A describer can't drop a
row, so the choice is made by which event types are registered.

The user comes from the event's context, as for the state rows. Messages are
in Alert Redux's language (spec §12.5), which is the server's, not the
viewer's: the describer runs on the server.
"""

from __future__ import annotations

from collections.abc import Callable
from datetime import datetime
from typing import Any

from homeassistant.components.logbook import (
    LOGBOOK_ENTRY_ENTITY_ID,
    LOGBOOK_ENTRY_MESSAGE,
    LOGBOOK_ENTRY_NAME,
    LazyEventPartialState,
)
from homeassistant.const import ATTR_ENTITY_ID, ATTR_FRIENDLY_NAME
from homeassistant.core import HomeAssistant, callback
from homeassistant.util import dt as dt_util

from .phrases import Phrases, get_phrases
from .const import (
    ATTR_DISABLED_UNTIL,
    ATTR_MISSING_INPUTS,
    ATTR_NAME,
    ATTR_SNOOZED_UNTIL,
    ATTR_SUPERSEDED_BY,
    DOMAIN,
    EVENT_CREATED,
    EVENT_DATA_RESTORED,
    EVENT_DELETED,
    EVENT_DISABLED,
    EVENT_NO_DATA,
    EVENT_SNOOZE_EXPIRED,
    EVENT_SNOOZED,
    EVENT_SUPERSEDED,
)

type Describe = Callable[[LazyEventPartialState], dict[str, Any]]


@callback
def async_describe_events(
    hass: HomeAssistant,
    async_describe_event: Callable[[str, str, Describe], None],
) -> None:
    """Describe the events that add something to the alerts' state rows."""

    def describer(message: Callable[[dict[str, Any]], str]) -> Describe:
        @callback
        def describe(event: LazyEventPartialState) -> dict[str, Any]:
            data = event.data
            return {
                LOGBOOK_ENTRY_NAME: data.get(ATTR_NAME),
                LOGBOOK_ENTRY_ENTITY_ID: data.get(ATTR_ENTITY_ID),
                LOGBOOK_ENTRY_MESSAGE: message(data),
            }

        return describe

    def phrase(key: str) -> Callable[[dict[str, Any]], str]:
        return lambda data: get_phrases(hass).text(f"logbook.{key}")

    def superseded(data: dict[str, Any]) -> str:
        phrases = get_phrases(hass)
        return phrases.text(
            "logbook.superseded",
            names=_names(hass, phrases, data.get(ATTR_SUPERSEDED_BY)),
        )

    def snoozed(data: dict[str, Any]) -> str:
        phrases = get_phrases(hass)
        return phrases.text(
            "logbook.snoozed", time=_when(phrases, data.get(ATTR_SNOOZED_UNTIL))
        )

    def no_data(data: dict[str, Any]) -> str:
        phrases = get_phrases(hass)
        inputs = data.get(ATTR_MISSING_INPUTS)
        return phrases.text(
            "logbook.no_data",
            inputs=(
                phrases.and_list(inputs)
                if inputs
                else phrases.text("logbook.unknown_inputs")
            ),
        )

    messages: dict[str, Callable[[dict[str, Any]], str]] = {
        EVENT_SNOOZED: snoozed,
        EVENT_SNOOZE_EXPIRED: phrase("snooze_expired"),
        EVENT_DISABLED: lambda data: _disabled(get_phrases(hass), data),
        EVENT_SUPERSEDED: superseded,
        EVENT_NO_DATA: no_data,
        EVENT_DATA_RESTORED: phrase("data_restored"),
        EVENT_CREATED: phrase("created"),
        EVENT_DELETED: phrase("deleted"),
    }
    for event_type, message in messages.items():
        async_describe_event(DOMAIN, event_type, describer(message))


def _disabled(phrases: Phrases, data: dict[str, Any]) -> str:
    if (until := data.get(ATTR_DISABLED_UNTIL)) is None:
        return phrases.text("logbook.disabled")
    return phrases.text("logbook.suspended", time=_when(phrases, until))


def _when(phrases: Phrases, value: datetime | str | None) -> str:
    """Return a time in the local time zone, with the date unless it's today.

    Event data read back from the database has its times as strings.
    """
    if isinstance(value, str):
        value = dt_util.parse_datetime(value)
    if value is None:
        return phrases.text("logbook.unknown_time")
    local = dt_util.as_local(value)
    if local.date() == dt_util.now().date():
        return phrases.clock(local)
    return phrases.date_time(local)


def _names(hass: HomeAssistant, phrases: Phrases, entity_ids: list[str] | None) -> str:
    """Return the alerts' names, falling back to their entity IDs."""
    names = []
    for entity_id in entity_ids or []:
        state = hass.states.get(entity_id)
        name = state.attributes.get(ATTR_FRIENDLY_NAME) if state else None
        names.append(name or entity_id)
    return phrases.and_list(names) if names else phrases.text("logbook.another_alert")
