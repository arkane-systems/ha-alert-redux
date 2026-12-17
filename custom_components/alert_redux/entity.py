"""The alert entities (spec §7, §11)."""

from __future__ import annotations

from collections.abc import Callable
from datetime import datetime, timedelta
import logging
from typing import Any

import voluptuous as vol

from homeassistant.const import Platform
from homeassistant.core import CALLBACK_TYPE, Context, HomeAssistant, callback
from homeassistant.exceptions import (
    HomeAssistantError,
    ServiceValidationError,
    TemplateError,
)
from homeassistant.helpers import config_validation as cv, entity_registry as er
from homeassistant.helpers.entity import Entity
from homeassistant.helpers.event import async_track_point_in_utc_time
from homeassistant.helpers.script import Script, async_validate_actions_config
from homeassistant.helpers.template import Template
from homeassistant.util import dt as dt_util

from .const import (
    ATTR_ACKNOWLEDGEABLE,
    ATTR_LATCHING,
    ATTR_ATTRIBUTE,
    ATTR_BROKEN_REFERENCES,
    ATTR_BUTTONS,
    ATTR_BUTTONS_REQUIRE_UNLOCK,
    ATTR_CONDITION,
    ATTR_DELAY_OFF,
    ATTR_DELAY_OFF_UNTIL,
    ATTR_DELAY_ON,
    ATTR_DELAY_ON_UNTIL,
    ATTR_DISABLED_UNTIL,
    ATTR_DISPLAY_MESSAGE,
    ATTR_DURATION,
    ATTR_DURATION_SECONDS,
    ATTR_EVENT_DATA,
    ATTR_EVENT_EXPIRES,
    ATTR_EVENT_TYPE,
    ATTR_FIRE_COUNT,
    ATTR_FIRE_DATA,
    ATTR_GENERATED_BY,
    ATTR_FIRING_SINCE,
    ATTR_HYSTERESIS,
    ATTR_KIND,
    ATTR_LAST_ACKED,
    ATTR_LAST_ACKED_BY,
    ATTR_LAST_DISABLED,
    ATTR_LAST_DISABLED_BY,
    ATTR_LAST_ENABLED,
    ATTR_LAST_ENABLED_BY,
    ATTR_LAST_ENDED,
    ATTR_LAST_FIRED,
    ATTR_LAST_SNOOZED,
    ATTR_LAST_SNOOZED_BY,
    ATTR_LAST_UNACKED,
    ATTR_LAST_UNACKED_BY,
    ATTR_MAXIMUM,
    ATTR_MESSAGE,
    ATTR_MINIMUM,
    ATTR_MISSING_INPUTS,
    ATTR_NAME,
    ATTR_NEW_STATE,
    ATTR_NEXT_REMINDER,
    ATTR_NOTIFIER_GROUPS,
    ATTR_NO_DATA_GRACE,
    ATTR_NO_DATA_GRACE_UNTIL,
    ATTR_NO_DATA_SINCE,
    ATTR_OFF_TEMPLATE,
    ATTR_OFF_TRIGGERS,
    ATTR_OLD_STATE,
    ATTR_ON_TEMPLATE,
    ATTR_ON_TRIGGERS,
    ATTR_PRE_ACKED_BY,
    ATTR_PRE_SNOOZED_UNTIL,
    ATTR_PRIORITY,
    ATTR_REASON,
    ATTR_REMINDER_SCHEDULE,
    ATTR_SNOOZED_UNTIL,
    ATTR_SOURCE_ENTITY,
    ATTR_SUBJECT_ENTITY,
    ATTR_SUPERSEDED_BY,
    ATTR_SUPERSEDES,
    ATTR_TARGET_STATE,
    ATTR_TARGET_STATES,
    ATTR_TEMPLATE,
    ATTR_THROTTLE,
    ATTR_THROTTLED_SINCE,
    ATTR_TRIGGERS,
    ATTR_TRIGGER_DATA,
    ATTR_USER_DISMISSABLE,
    ATTR_USER_ID,
    ATTR_VALUE,
    ATTR_VALUE_TEMPLATE,
    CONDITION_KINDS,
    CONF_ACKNOWLEDGEABLE,
    CONF_LATCHING,
    CONF_ACTION,
    CONF_AREA_ID,
    CONF_LABELS,
    CONF_REQUIRE_UNLOCK,
    CONF_ALERT,
    CONF_ALERT_STATES,
    CONF_ATTRIBUTE,
    CONF_BUTTON_SNOOZE_DURATION,
    CONF_BUTTONS,
    CONF_CONDITION,
    CONF_DELAY_OFF,
    CONF_DELAY_ON,
    CONF_DISPLAY_MESSAGE,
    CONF_DONE_MESSAGE,
    CONF_DONE_TITLE,
    CONF_DURATION,
    CONF_ENDS_BY_ITSELF,
    CONF_ENTITY_ID,
    CONF_EVENT_DATA,
    CONF_EVENT_TYPE,
    CONF_HYSTERESIS,
    CONF_ICON,
    CONF_KIND,
    CONF_LABEL,
    CONF_MAXIMUM,
    CONF_MESSAGE,
    CONF_MINIMUM,
    CONF_NOTIFIER_GROUPS,
    CONF_NO_DATA_GRACE,
    CONF_OFF_TEMPLATE,
    CONF_OFF_TRIGGERS,
    CONF_ON_TEMPLATE,
    CONF_ON_TRIGGERS,
    CONF_PRIORITY,
    CONF_REMINDER_MESSAGE,
    CONF_REMINDER_TITLE,
    CONF_REMINDER_SCHEDULE,
    CONF_SUBJECT_ENTITY,
    CONF_SUPERSEDES,
    CONF_TARGET_STATE,
    CONF_TEMPLATE,
    CONF_THROTTLE,
    CONF_TITLE,
    CONF_TRIGGERS,
    CONF_USER_DISMISSABLE,
    CONF_VALUE_TEMPLATE,
    DATA_LABEL,
    INTERRUPTION_LEVELS,
    DATA_PROXIES,
    DATA_STARTUP_UNTIL,
    DATA_SUMMARY,
    DATA_SUPERSESSION,
    DEFAULT_PRIORITY_ICONS,
    DOMAIN,
    EVENT_ACKED,
    EVENT_CREATED,
    EVENT_DATA_RESTORED,
    EVENT_DISABLED,
    EVENT_ENABLED,
    EVENT_ENDED,
    EVENT_FIRED,
    EVENT_KINDS,
    EVENT_NO_DATA,
    EVENT_SNOOZE_EXPIRED,
    EVENT_SNOOZED,
    EVENT_SUPERSEDED,
    EVENT_UNACKED,
    AlertKind,
    AlertState,
    EndReason,
    Priority,
)
from .definitions import AlertDefinition, RelationshipResolver, generator_unique_id
from .exposure import ASSIST, async_set_exposure
from .labels import async_apply_label
from .placement import async_apply_placement, async_follow_placement
from .messages import Messages, MessageTracker, alert_variables, message_context
from .buttons import BUTTON_ACK, BUTTON_SNOOZE, alert_buttons, custom_button_key
from .model import (
    AlertRuntime,
    Change,
    OnOffSides,
    Reading,
    Settings,
    Throttle,
    ThrottleDecision,
    Timing,
    Transition,
    snooze_end_reminder,
    threshold_holds,
    to_timedelta,
)
from .notifications import (
    REASON_DONE,
    REASON_ON,
    REASON_REMINDER,
    REASON_THROTTLE_SUMMARY,
    async_notifications_acknowledged,
    async_send_notification,
    build_notification,
    effective_groups,
    group_names,
    throttle_summary_message,
)
from .phrases import get_phrases
from .notifier import Notification
from .sources import (
    Source,
    SourceSet,
    StateSource,
    TemplateSource,
    ThresholdSource,
    template_truth,
    value_template,
)
from .store import AlertStore
from .summary import AlertReport, SummaryCoordinator
from .supersession import DoneDecision, Supersession, relationship_targets
from .triggers import TriggerWatcher, bus_event_trigger

_LOGGER = logging.getLogger(__name__)

# The event announcing each kind of change (spec §11.3).
_CHANGE_EVENTS = {
    Change.FIRED: EVENT_FIRED,
    Change.ENDED: EVENT_ENDED,
    Change.NO_DATA: EVENT_NO_DATA,
    Change.ACKED: EVENT_ACKED,
    Change.UNACKED: EVENT_UNACKED,
    Change.SNOOZED: EVENT_SNOOZED,
    Change.SNOOZE_EXPIRED: EVENT_SNOOZE_EXPIRED,
    Change.DISABLED: EVENT_DISABLED,
    Change.ENABLED: EVENT_ENABLED,
    Change.DATA_RESTORED: EVENT_DATA_RESTORED,
}


class PointTimer:
    """A one-shot timer that runs an action at a point in time."""

    def __init__(self, action: Callable[[datetime], None]) -> None:
        """Initialize the timer, unset."""
        self._action = action
        self._unsub: CALLBACK_TYPE | None = None
        self.when: datetime | None = None

    @property
    def pending(self) -> bool:
        """Return whether the timer is set."""
        return self._unsub is not None

    @callback
    def at(self, hass: HomeAssistant, when: datetime | None) -> None:
        """Run the action at when, or never for None; the same time isn't re-set."""
        if when == self.when and (when is None or self.pending):
            return
        self.cancel()
        if when is not None:
            self.when = when
            self._unsub = async_track_point_in_utc_time(hass, self._run, when)

    @callback
    def cancel(self) -> None:
        """Unset the timer."""
        if self._unsub is not None:
            self._unsub()
            self._unsub = None
        self.when = None

    @callback
    def _run(self, now: datetime) -> None:
        self._unsub = None
        self.when = None
        self._action(now)


def create_alert_entity(
    definition: AlertDefinition, store: AlertStore, settings: Settings
) -> AlertEntity:
    """Return the entity for an alert definition, according to its kind."""
    kind = AlertKind(definition.data[CONF_KIND])
    if kind in CONDITION_KINDS:
        return ConditionAlertEntity(definition, store, settings)
    if kind in EVENT_KINDS:
        return EventAlertEntity(definition, store, settings)
    return ManualAlertEntity(definition, store, settings)


class AlertEntity(Entity):
    """One configured alert: what every kind shares.

    Not used on its own; each kind's class adds its inputs (spec §4).
    """

    _attr_should_poll = False
    _attr_translation_key = "alert"
    # Whether the alert has inputs to wait for when it's enabled (spec §6.3).
    _awaits_data = False
    # Whether a firing runs for a duration and then ends (spec §4.2, §4.3).
    _has_duration = False
    # Whether the fire data is a trigger's variables, shown to message templates
    # as trigger rather than fire_data (spec §9.5).
    _fire_data_is_trigger = False
    _unrecorded_attributes = frozenset({ATTR_MESSAGE, ATTR_DISPLAY_MESSAGE})

    def __init__(
        self, definition: AlertDefinition, store: AlertStore, settings: Settings
    ) -> None:
        """Initialize the alert from its definition."""
        self._store = store
        self._settings = settings
        self._kind = AlertKind(definition.data[CONF_KIND])
        self._runtime = AlertRuntime()
        self._messages: Messages | None = None
        self._message_tracker: MessageTracker | None = None
        self._message_key: tuple[Any, ...] | None = None
        # Whether this alert has been given the alerts label (spec §11.5).
        self._labelled = False
        self._placed = False
        # The placement last given to the registry, so a change can be followed.
        self._applied_placement = definition.placement
        # Whether it's been exposed to Assist, and which proxies have been
        # exposed to Alexa and Google, once each (spec §14.1, §14.2).
        self._assist_exposed = False
        self.proxies_exposed: set[str] = set()
        self._reminder_timer = PointTimer(self._async_reminder_due)
        # A reminder held for a superseding alert about to fire (spec §8.1): the
        # time it was moved to, while next_reminder is still that time.
        self._reminder_held: datetime | None = None
        self._snooze_timer = PointTimer(self._async_snooze_due)
        self._suspension_timer = PointTimer(self._async_suspension_due)
        # When a duration runs out: event alerts, and manual alerts that end by
        # themselves (spec §4.2, §4.3).
        self._expiry_timer = PointTimer(self._async_expired)
        # Supersession (spec §8): the on notification waiting out the debounce,
        # and done notifications held for the done window (§9.7).
        self._on_debounce_timer = PointTimer(self._async_on_debounce_due)
        self._done_timer = PointTimer(self._async_done_due)
        self._held_dones: list[Transition] = []
        # Being deleted, not just unloaded: see async_will_remove_from_hass.
        self._deleted = False
        self._superseded_by: list[str] = []
        self._broken_references: list[str] = []
        # The superseded alerts last shown: a generated alert's change as other
        # generators' alerts come and go (spec §12.3).
        self._shown_supersedes: list[str] = []
        self._pre_ack_timer = PointTimer(self._async_pre_ack_due)
        # When throttling ends (spec §9.8).
        self._throttle_timer = PointTimer(self._async_throttle_due)
        # Whether the alert was firing, and acknowledged, at the last write; None
        # before the first.
        self._was_firing: bool | None = None
        self._was_acked: bool | None = None
        self._was_latched: bool | None = None
        self._attr_unique_id = definition.unique_id
        # Set by the generator that made the alert (spec §12.3).
        self.relationship_resolver: RelationshipResolver | None = None
        self._configure(definition)

    def _configure(self, definition: AlertDefinition) -> None:
        """Take the alert's configuration from its definition."""
        self._definition = definition
        data = definition.data
        self._priority = Priority(data[CONF_PRIORITY])
        self._acknowledgeable: bool = data[CONF_ACKNOWLEDGEABLE]
        # Kept until acknowledged (spec §10); only an acknowledgeable alert can be.
        self._latching: bool = self._acknowledgeable and data.get(CONF_LATCHING, False)
        # The alert's own duration, if it has one and it's set (§4.2, §4.3).
        self._own_duration = to_timedelta(data.get(CONF_DURATION))
        self._explicit_subject: str | None = data.get(CONF_SUBJECT_ENTITY) or None
        self._message: str | None = data.get(CONF_MESSAGE) or None
        self._display_message: str | None = data.get(CONF_DISPLAY_MESSAGE) or None
        self._reminder_message: str | None = data.get(CONF_REMINDER_MESSAGE) or None
        self._done_message: str | None = data.get(CONF_DONE_MESSAGE) or None
        # Notification titles (spec §9.5): by reason, None for the alert's name.
        # A reminder's falls back to the on title; the done title doesn't, so
        # a done notification never carries a firing title.
        title = data.get(CONF_TITLE) or None
        self._titles: dict[str, str | None] = {
            REASON_ON: title,
            REASON_REMINDER: data.get(CONF_REMINDER_TITLE) or title,
            REASON_DONE: data.get(CONF_DONE_TITLE) or None,
        }
        # None means the defaults; a list, even an empty one, is the alert's own.
        self._notifier_groups: list[str] | None = data.get(CONF_NOTIFIER_GROUPS)
        self._own_schedule: list[float] | None = data.get(CONF_REMINDER_SCHEDULE)
        # Absent means the default throttle; empty means none (spec §9.8).
        self._has_own_throttle = CONF_THROTTLE in data
        self._own_throttle = Throttle.from_stored(data.get(CONF_THROTTLE))
        # Notification buttons (spec §9.11).
        self._custom_buttons: list[dict[str, Any]] = [
            dict(button) for button in data.get(CONF_BUTTONS) or []
        ]
        self._own_button_snooze = to_timedelta(data.get(CONF_BUTTON_SNOOZE_DURATION))
        self._supersedes: list[dict[str, Any]] = [
            dict(rel) for rel in data.get(CONF_SUPERSEDES) or []
        ]
        self._attr_name = definition.name
        self._attr_icon = data.get(CONF_ICON) or DEFAULT_PRIORITY_ICONS[self._priority]

    @property
    def subject_entity(self) -> str | None:
        """Return the entity the alert is about, if any (spec §9.5)."""
        return self._explicit_subject

    @property
    def definition(self) -> AlertDefinition:
        """Return what the alert was built from."""
        return self._definition

    def _generated_by(self) -> str | None:
        """Return the generator sensor's entity ID, for a generated alert."""
        if (generator := self._definition.generator) is None:
            return None
        return er.async_get(self.hass).async_get_entity_id(
            Platform.SENSOR, DOMAIN, generator_unique_id(generator)
        )

    @property
    def _variables(self) -> dict[str, Any]:
        """Return the extra variables for the alert's templates (a generated
        alert's target, spec §12.3)."""
        return dict(self._definition.variables)

    @property
    def priority(self) -> Priority:
        """Return the alert's priority."""
        return self._priority

    @property
    def firing(self) -> bool:
        """Return whether the alert is firing (spec §3)."""
        return self._runtime.firing

    @property
    def latched(self) -> bool:
        """Return whether the alert is latched: it stopped firing without being
        acknowledged, and is kept until it is (spec §10)."""
        return self._runtime.state is AlertState.LATCHED

    @property
    def acknowledgeable(self) -> bool:
        """Return whether the alert can be acknowledged and snoozed (§6.1)."""
        return self._acknowledgeable

    @property
    def snoozed_until(self) -> datetime | None:
        """Return when the alert's snooze runs out, if it's snoozed (§6.2)."""
        return self._runtime.snoozed_until

    @property
    def last_ended(self) -> datetime | None:
        """Return when the alert last stopped firing."""
        return self._runtime.last_ended

    @property
    def fires_at(self) -> datetime | None:
        """Return when the alert will fire, if a delay_on is counting down.

        Only condition alerts can say; others fire unannounced.
        """
        runtime = self._runtime
        return None if runtime.firing else runtime.delay_on_until

    @property
    def supersedes(self) -> list[dict[str, Any]]:
        """Return the alert's supersession relationships (§8), by entity ID.

        A generated alert's relationships to another generator are to that
        generator's alert for the same target, if it has one (spec §12.3).
        """
        if self.relationship_resolver is None:
            return self._supersedes
        return self.relationship_resolver(self._definition, self._supersedes)

    @property
    def references(self) -> list[str]:
        """Return the alerts this one refers to: those it supersedes (§12.4).

        A generator's alert for the same target isn't one: its absence is
        normal, not a broken reference.
        """
        return relationship_targets(self._supersedes)

    @property
    def context(self) -> Context | None:
        """Return the context of the change being handled, if any."""
        return self._context

    @property
    def _supersession(self) -> Supersession:
        return self.hass.data[DOMAIN][DATA_SUPERSESSION]

    @property
    def _summary(self) -> SummaryCoordinator:
        return self.hass.data[DOMAIN][DATA_SUMMARY]

    @property
    def _duration(self) -> timedelta | None:
        """Return the duration a firing runs for, if this alert has one.

        Event alerts always have one; a manual alert has one only if it's set to
        end by itself (spec §4.2, §4.3). Either way it's the alert's own, or else
        its priority's default.
        """
        if not self._has_duration:
            return None
        return self._own_duration or self._settings.event_durations[self._priority]

    @property
    def _reminder_schedule(self) -> tuple[float, ...]:
        """Return the reminder schedule: the alert's own, or else the default.

        An alert with a duration that doesn't outlast the first interval sends no
        reminders: it just fires and expires (spec §9.6). A latching one does:
        its reminders carry on once it has ended (§10).
        """
        if self._own_schedule is not None:
            schedule = tuple(self._own_schedule)
        else:
            schedule = self._settings.reminder_schedule
        if (
            self._has_duration
            and not self._latching
            and schedule
            and self._duration <= timedelta(minutes=schedule[0])
        ):
            return ()
        return schedule

    @property
    def _throttle(self) -> Throttle | None:
        """Return the throttle: the alert's own, or else the default (§9.8)."""
        if self._has_own_throttle:
            return self._own_throttle
        return self._settings.throttle

    @property
    def button_snooze(self) -> timedelta:
        """Return how long the Snooze button snoozes: the alert's own, or else the
        default."""
        return self._own_button_snooze or self._settings.button_snooze_duration

    @property
    def state(self) -> str:
        """Return the alert's state."""
        return self._runtime.state

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return the alert's state details and configuration (spec §11.1)."""
        runtime = self._runtime
        now = dt_util.utcnow()
        attributes: dict[str, Any] = {
            ATTR_KIND: self._kind,
            ATTR_PRIORITY: self._priority,
            ATTR_ACKNOWLEDGEABLE: self._acknowledgeable,
            ATTR_LATCHING: self._latching,
            ATTR_SUBJECT_ENTITY: self.subject_entity,
            ATTR_FIRING_SINCE: runtime.firing_since,
            ATTR_LAST_FIRED: runtime.last_fired,
            ATTR_LAST_ENDED: runtime.last_ended,
            ATTR_FIRE_COUNT: runtime.fire_count,
            ATTR_LAST_ACKED: runtime.last_acked,
            ATTR_LAST_ACKED_BY: runtime.last_acked_by,
            ATTR_LAST_UNACKED: runtime.last_unacked,
            ATTR_LAST_UNACKED_BY: runtime.last_unacked_by,
            ATTR_SNOOZED_UNTIL: runtime.snoozed_until,
            ATTR_LAST_SNOOZED: runtime.last_snoozed,
            ATTR_LAST_SNOOZED_BY: runtime.last_snoozed_by,
            ATTR_DISABLED_UNTIL: runtime.disabled_until,
            ATTR_LAST_DISABLED: runtime.last_disabled,
            ATTR_LAST_DISABLED_BY: runtime.last_disabled_by,
            ATTR_LAST_ENABLED: runtime.last_enabled,
            ATTR_LAST_ENABLED_BY: runtime.last_enabled_by,
            ATTR_MESSAGE: self._messages.message if self._messages else None,
            ATTR_DISPLAY_MESSAGE: (
                self._messages.display_message if self._messages else None
            ),
            ATTR_NOTIFIER_GROUPS: group_names(
                self.hass, effective_groups(self._settings, self._notifier_groups)
            ),
            ATTR_REMINDER_SCHEDULE: list(self._reminder_schedule),
            ATTR_NEXT_REMINDER: runtime.next_reminder,
            ATTR_THROTTLE: throttle.to_stored() if (throttle := self._throttle) else None,
            ATTR_THROTTLED_SINCE: runtime.throttled_since,
            ATTR_SUPERSEDES: self._shown_supersedes,
            ATTR_SUPERSEDED_BY: self._superseded_by,
            ATTR_PRE_ACKED_BY: self._supersession.entity_ids(
                runtime.live_pre_acks(now)
            ),
            ATTR_PRE_SNOOZED_UNTIL: runtime.pre_ack_deadline(now),
            ATTR_BROKEN_REFERENCES: self._broken_references,
            ATTR_BUTTONS: [button[CONF_LABEL] for button in self._custom_buttons],
            ATTR_BUTTONS_REQUIRE_UNLOCK: [
                button[CONF_LABEL]
                for button in self._custom_buttons
                if button.get(CONF_REQUIRE_UNLOCK)
            ],
            ATTR_GENERATED_BY: self._generated_by(),
        }
        if (duration := self._duration) is not None:
            attributes[ATTR_DURATION] = duration.total_seconds()
            attributes[ATTR_EVENT_EXPIRES] = runtime.event_expires
        return attributes

    async def async_added_to_hass(self) -> None:
        """Restore the persisted state, or announce a new alert.

        An alert that hasn't been given the alerts label yet gets it now, whether
        it's new or existed before the label did. That happens once per alert, so
        removing the label from an alert is left alone. Being exposed to Assist
        follows the same rule (spec §14.1).
        """
        assert self.unique_id is not None
        self._supersession.async_invalidate()
        record = self._store.get_alert(self.unique_id)
        if record is not None:
            self._runtime = AlertRuntime.from_dict(record["runtime"])
            self._labelled = record.get("labelled", False)
            self._placed = record.get("placed", False)
            self._assist_exposed = record.get("assist_exposed", False)
            self.proxies_exposed = set(record.get("proxies_exposed", ()))
        if not self._labelled:
            self._labelled = True
            if (label_id := self.hass.data[DOMAIN].get(DATA_LABEL)) is not None:
                async_apply_label(self.hass, self.entity_id, label_id)
        if not self._placed:
            # Once: the area and labels its configuration names (spec §11.6).
            self._placed = True
            if (placement := self._definition.placement) is not None:
                async_apply_placement(self.hass, self.entity_id, placement)
        if not self._assist_exposed:
            self._assist_exposed = async_set_exposure(
                self.hass, self.entity_id, {ASSIST: True}
            )
        self._async_restored()
        if (
            self._runtime.state in (AlertState.ACTIVE, AlertState.LATCHED)
            and not self._runtime.next_reminder
        ):
            # E.g. an alert that was firing before reminders existed.
            self._runtime.plan_reminder(self._reminder_schedule, dt_util.utcnow())
        expired = False
        if self._has_duration and self._runtime.firing:
            if self._runtime.event_expires is None:
                # Shouldn't happen, but a firing must always run out.
                self._runtime.event_expires = (
                    self._runtime.last_fired or dt_util.utcnow()
                ) + self._duration
            expired = self._runtime.event_expires <= dt_util.utcnow()
        if expired:
            # A duration that ran out while Home Assistant was down ends now, with
            # the done notification (spec §15.1): on its timer, just after the
            # first state is written, so the logbook shows an ordinary ending
            # (§11.4). Its other deadlines wait: ending clears or resets them.
            self._expiry_timer.at(self.hass, self._runtime.event_expires)
        else:
            # A reminder that fell due, or a snooze that ran out, while Home
            # Assistant was down is dealt with now (spec §15.1).
            self._async_update_timers()
        self._persist()
        if record is None:
            self._fire_event(EVENT_CREATED, None)

    @callback
    def async_mark_deleted(self) -> None:
        """Say the alert is being deleted, before it's removed."""
        self._deleted = True

    async def async_removed_from_registry(self) -> None:
        """Deleted with its subentry: HA calls this before removing it."""
        self.async_mark_deleted()

    async def async_will_remove_from_hass(self) -> None:
        """Stop rendering the messages, and the timers.

        Held done notifications are sent rather than lost (fail loud), unless the
        alert is being deleted: its notifications are cleared, and a done one sent
        now would stay on show for an alert that no longer exists.
        """
        self._supersession.async_invalidate()
        if self._deleted:
            self._held_dones = []
        self._async_done_due(dt_util.utcnow())
        self._async_stop_messages()
        self._async_cancel_timers()
        assert self.unique_id is not None
        self._summary.async_withdraw(self.unique_id)

    @callback
    def async_write_ha_state(self) -> None:
        """Bring the rendered messages and supersession up to date, then write.

        A change in whether the alert is firing is passed on to the alerts it
        supersedes, and every write is reported to the summary (spec §11.2).
        """
        supersession = self._supersession
        self._async_sync_messages()
        self._superseded_by = supersession.superseded_by(self.entity_id)
        self._broken_references = supersession.broken_references(self)
        self._shown_supersedes = relationship_targets(self.supersedes)
        super().async_write_ha_state()
        assert self.unique_id is not None
        self._summary.async_report(
            self.unique_id,
            AlertReport(
                self.entity_id,
                self._runtime.state,
                self._priority,
                self._runtime.no_data_since is not None,
                bool(self._superseded_by),
            ),
        )
        firing = self._runtime.firing
        if firing != self._was_firing:
            started = firing and self._was_firing is False
            self._was_firing = firing
            supersession.async_firing_changed(self, started=started)
        # Acknowledgements propagate (spec §8.2), and clear the alert's
        # notifications (§9.10), but not when restored. Snoozing is acknowledging.
        acked = self._runtime.state is AlertState.ACK
        if acked != self._was_acked:
            was_acked, self._was_acked = self._was_acked, acked
            if was_acked is not None:
                if acked:
                    async_notifications_acknowledged(self.hass, self.entity_id)
                supersession.async_ack_changed(self, acked=acked)
        # A latched alert that's acknowledged, released, or disabled clears its
        # notifications as acknowledging does; firing again doesn't (spec §10).
        latched = self._runtime.state is AlertState.LATCHED
        if latched != self._was_latched:
            was_latched, self._was_latched = self._was_latched, latched
            if was_latched and not firing:
                async_notifications_acknowledged(self.hass, self.entity_id)
        # The voice proxies follow (spec §14.2).
        if (proxies := self.hass.data[DOMAIN].get(DATA_PROXIES)) is not None:
            proxies.async_alert_written(self)

    @callback
    def async_proxy_exposed(self, kind: str) -> None:
        """Remember that a proxy has been exposed, once (spec §14.2)."""
        self.proxies_exposed.add(kind)
        self._persist()

    @callback
    def async_proxy_forgotten(self, kind: str) -> None:
        """Forget a removed proxy's exposure, so a new one is exposed again."""
        if kind in self.proxies_exposed:
            self.proxies_exposed.discard(kind)
            self._persist()

    @callback
    def async_superseders_changed(self, *, announce: bool) -> None:
        """Show which firing alerts supersede this one, now (spec §8.1).

        With announce, a firing alert that has just become superseded says so
        with the superseded event (§11.3).
        """
        if self.hass is None:
            return
        old = self._superseded_by
        supersession = self._supersession
        if (
            supersession.superseded_by(self.entity_id) == old
            and supersession.broken_references(self) == self._broken_references
            and relationship_targets(self.supersedes) == self._shown_supersedes
        ):
            return
        self.async_write_ha_state()
        if announce and self._runtime.firing and not old and self._superseded_by:
            self._context = None
            self._fire_event(
                EVENT_SUPERSEDED,
                self.state,
                {ATTR_SUPERSEDED_BY: self._superseded_by},
            )

    @callback
    def async_add_pre_ack(
        self, source: str, until: datetime | None, context: Context | None
    ) -> None:
        """Take a pre-acknowledgement propagated from a superseded alert (§8.3).

        source is that alert's unique ID, which survives renames; until makes
        it a pre-snooze. An active alert is acknowledged, or
        snoozed until then, at once; the pre-acknowledgement also covers a
        later firing while the source stays acknowledged.
        """
        if not self._acknowledgeable:
            return
        runtime = self._runtime
        runtime.pre_acks[source] = until
        self._context = context
        if runtime.state not in (AlertState.ACTIVE, AlertState.LATCHED):
            self._async_update_timers()
            self.async_write_ha_state()
            self._persist()
            return
        self._async_act_on_propagation(source, until)

    @callback
    def async_propagate_latch_ack(
        self, source: str, until: datetime | None, context: Context | None
    ) -> None:
        """Take an acknowledgement propagated from a latched superseded alert.

        A latched source isn't firing, so nothing is left to pre-acknowledge: it
        acts only on this alert being latched too (spec §10).
        """
        if not self._acknowledgeable or self._runtime.state is not AlertState.LATCHED:
            return
        self._context = context
        self._async_act_on_propagation(source, until)

    @callback
    def _async_act_on_propagation(self, source: str, until: datetime | None) -> None:
        """Acknowledge an active or latched alert at once, or snooze it until
        then, for a propagated acknowledgement (spec §8.2, §10)."""
        runtime = self._runtime
        now = dt_util.utcnow()
        pre_acked = {ATTR_PRE_ACKED_BY: self._supersession.entity_ids([source])}
        if until is None:
            transition = runtime.ack(now, self._user_id)
            assert transition is not None
            self._apply(EVENT_ACKED, transition, pre_acked)
            if transition.old_state is AlertState.LATCHED:
                self._supersession.async_latch_acked(self)
        else:
            self._apply_changes(
                runtime.snooze(now, until, self._user_id),
                {Change.SNOOZED: {ATTR_SNOOZED_UNTIL: until}, Change.ACKED: pre_acked},
            )

    @callback
    def async_remove_pre_ack(self, source: str) -> None:
        """Cancel a pre-acknowledgement: its source is no longer acknowledged."""
        if source not in self._runtime.pre_acks:
            return
        del self._runtime.pre_acks[source]
        self._async_update_timers()
        self.async_write_ha_state()
        self._persist()

    @callback
    def async_drop_pre_acks(self, is_stale: Callable[[str], bool]) -> None:
        """Drop the pre-acknowledgements whose source is stale."""
        pre_acks = self._runtime.pre_acks
        if stale := [source for source in pre_acks if is_stale(source)]:
            for source in stale:
                del pre_acks[source]
            self._async_update_timers()
            self.async_write_ha_state()
            self._persist()

    @callback
    def _async_pre_ack_due(self, _now: datetime) -> None:
        """Forget pre-snoozes that have run out, so the attributes stay right."""
        if self._runtime.prune_pre_acks(dt_util.utcnow()):
            self._async_update_timers()
            self.async_write_ha_state()
            self._persist()

    def _pre_ack_new_firing(self, now: datetime) -> list[str] | None:
        """Start a new firing acknowledged, if it's been pre-acknowledged (§8.3)."""
        if not self._acknowledgeable:
            return None
        return self._runtime.apply_pre_ack(now, self._supersession.acknowledged())

    @callback
    def async_superseder_ended(self) -> None:
        """Drop held done notifications: a superseding alert's covers them (§9.7)."""
        if self._held_dones:
            _LOGGER.debug(
                "%s: done notification dropped; a superseding alert ended too",
                self.entity_id,
            )
            self._held_dones = []
            self._done_timer.cancel()

    @callback
    def _async_sync_messages(self) -> None:
        """Render the messages while firing or latched, restarting when their
        inputs change.

        The context is the on notification's (spec §9.5), so the card shows the on
        message as it would be sent.
        """
        runtime = self._runtime
        key = (
            (
                # The default message, and duration, follow the language.
                get_phrases(self.hass).language,
                self.name,
                self._priority,
                self.subject_entity,
                self._message,
                self._display_message,
                runtime.fire_count,
                runtime.fire_data,
                tuple(self._variables.items()),
            )
            if runtime.firing or runtime.latched
            else None
        )
        if key == self._message_key:
            return
        self._async_stop_messages()
        self._message_key = key
        if key is None:
            return
        self._message_tracker = MessageTracker(
            self.hass,
            self._message,
            self._display_message,
            self._message_context(REASON_ON),
            f"{self.entity_id} message",
            self._async_messages_updated,
        )
        self._messages = self._message_tracker.async_start()

    def _message_context(
        self,
        reason: str,
        *,
        transition: Transition | None = None,
        duration_seconds: float = 0,
    ) -> dict[str, Any]:
        """Return the message template variables, for a notification or the card.

        An ending transition supplies the details of the firing that ended. A
        reminder of a latched alert, and the done notification of a firing that
        latched, say so with latched (spec §10).
        """
        runtime = self._runtime
        data = transition.fire_data if transition else runtime.fire_data
        if transition is not None:
            latched = transition.new_state is AlertState.LATCHED
        else:
            latched = reason == REASON_REMINDER and runtime.latched
        is_trigger = self._fire_data_is_trigger
        return message_context(
            self.hass,
            name=str(self.name),
            entity_id=self.entity_id,
            priority=self._priority,
            icon=self.icon,
            subject_entity=self.subject_entity,
            fire_count=transition.fire_count if transition else runtime.fire_count,
            fire_data=None if is_trigger else data,
            trigger=(data or {}) if is_trigger else None,
            reason=reason,
            duration_seconds=(
                transition.duration_seconds or 0 if transition else duration_seconds
            ),
            end_reason=transition.reason if transition else None,
            started=transition.started if transition else None,
            ended=(
                transition.ended
                if transition
                else runtime.last_ended if latched else None
            ),
            latched=latched,
            extra=self._variables,
        )

    @callback
    def _async_notify(
        self,
        reason: str,
        template: str | None,
        variables: dict[str, Any],
        **options: Any,
    ) -> None:
        """Send a notification; options go to async_send_notification."""
        async_send_notification(
            self.hass,
            groups=effective_groups(self._settings, self._notifier_groups),
            **self._notification_details(reason, template, variables),
            **options,
        )

    def _notification_details(
        self, reason: str, template: str | None, variables: dict[str, Any]
    ) -> dict[str, Any]:
        """Return what every notification of the alert's is built from."""
        assert self.unique_id is not None
        return {
            "entity_id": self.entity_id,
            "title": str(self.name),
            "template": template,
            "variables": variables,
            "title_template": self._titles.get(reason),
            "buttons": alert_buttons(
                get_phrases(self.hass),
                self.unique_id,
                self._custom_buttons,
                acknowledgeable=self._acknowledgeable,
                snooze=self.button_snooze,
            ),
            "urgency": self._priority.urgency,
            "interruption": INTERRUPTION_LEVELS.get(self._priority),
        }

    def quiet_hours_reminder(self) -> Notification | None:
        """Return the reminder sent when quiet hours end, with the real firing
        duration; None unless the alert is active or latched, and not
        superseded (§9.9, §10)."""
        runtime = self._runtime
        if (
            runtime.state not in (AlertState.ACTIVE, AlertState.LATCHED)
            or self._superseded_by
        ):
            return None
        duration = self._reminder_duration(dt_util.utcnow())
        return build_notification(
            self.hass,
            **self._notification_details(
                REASON_REMINDER,
                self._reminder_message,
                self._message_context(REASON_REMINDER, duration_seconds=duration),
            ),
        )

    @callback
    def _async_notify_on(self) -> None:
        """Send the on notification of a new firing, or of firing again.

        An alert that something supersedes waits out the debounce first, to see
        whether a superseding alert fires too (spec §8.1).
        """
        if not self._supersession.has_superseders(self.entity_id):
            self._async_send_on()
            return
        now = dt_util.utcnow()
        debounce = self._settings.supersession_debounce
        if debounce <= timedelta(0):
            self._async_on_debounce_due(now)
        else:
            self._on_debounce_timer.at(self.hass, now + debounce)

    @callback
    def _async_on_debounce_due(self, _now: datetime) -> None:
        """Send the on notification, unless superseded or no longer active.

        A dropped on notification isn't sent later.
        """
        if self._runtime.state is not AlertState.ACTIVE:
            return
        if self._supersession.superseded_by(self.entity_id):
            _LOGGER.debug("%s: on notification superseded", self.entity_id)
            return
        self._async_send_on()

    @callback
    def _async_send_on(self) -> None:
        """Send the on notification, unless throttled (spec §9.8).

        The one that starts throttling is marked; while throttled, it's held.
        """
        decision = self._runtime.throttle_note(dt_util.utcnow(), self._throttle)
        self._async_throttle_changed()
        if decision is ThrottleDecision.HOLD:
            _LOGGER.debug("%s: on notification held; throttled", self.entity_id)
            return
        self._async_notify(
            REASON_ON,
            self._message,
            self._message_context(REASON_ON),
            throttle_starts=decision is ThrottleDecision.START,
        )

    @callback
    def _async_notify_done(self, transition: Transition) -> None:
        """Send the done notification of an ended firing (spec §9.7).

        A superseded alert's is dropped if a superseding alert ends within the
        done window of it, before or after.
        """
        if self._supersession.has_superseders(self.entity_id):
            now = dt_util.utcnow()
            decision = self._supersession.done_decision(self.entity_id, now)
            if decision is DoneDecision.DROP:
                _LOGGER.debug(
                    "%s: done notification dropped; a superseding alert ended too",
                    self.entity_id,
                )
                return
            if decision is DoneDecision.HOLD:
                self._held_dones.append(transition)
                self._done_timer.at(self.hass, now + self._settings.done_window)
                return
        self._async_send_done(transition)

    @callback
    def _async_done_due(self, _now: datetime) -> None:
        """Send the held done notifications: no superseding alert ended in time."""
        held, self._held_dones = self._held_dones, []
        self._done_timer.cancel()
        for transition in held:
            self._async_send_done(transition)

    @callback
    def _async_send_done(self, transition: Transition) -> None:
        """Send the done notification, unless throttled: then it's held, and the
        throttling summary covers it (spec §9.7, §9.8)."""
        if self._runtime.throttle_hold_done(dt_util.utcnow(), transition):
            _LOGGER.debug("%s: done notification held; throttled", self.entity_id)
            self._async_throttle_changed()
            return
        self._async_notify(
            REASON_DONE,
            self._done_message,
            self._message_context(REASON_DONE, transition=transition),
        )

    @callback
    def _async_update_timers(self) -> None:
        """Set the timers to the runtime's deadlines: reminder, snooze, suspension,
        and, if this alert has a duration, its expiry."""
        self._reminder_timer.at(self.hass, self._runtime.next_reminder)
        self._snooze_timer.at(self.hass, self._runtime.snoozed_until)
        self._suspension_timer.at(self.hass, self._runtime.disabled_until)
        self._pre_ack_timer.at(self.hass, self._runtime.next_pre_ack_expiry())
        self._throttle_timer.at(
            self.hass, self._runtime.throttle_end_due(self._throttle)
        )
        self._expiry_timer.at(self.hass, self._runtime.event_expires)

    @callback
    def _async_cancel_timers(self) -> None:
        self._reminder_timer.cancel()
        self._snooze_timer.cancel()
        self._suspension_timer.cancel()
        self._on_debounce_timer.cancel()
        self._done_timer.cancel()
        self._pre_ack_timer.cancel()
        self._throttle_timer.cancel()
        self._expiry_timer.cancel()

    @callback
    def _async_expired(self, _now: datetime) -> None:
        """End the firing: its duration has run out.

        It ended at its expiry, even if that passed while Home Assistant was down.
        """
        self._context = None
        ended = self._runtime.event_expires or dt_util.utcnow()
        if (
            transition := self._runtime.end(
                ended, EndReason.RESOLVED, latching=self._latching
            )
        ) is None:
            return
        # A latched alert's reminders carry on (spec §10).
        self._runtime.plan_reminder(self._reminder_schedule, ended)
        self._apply(EVENT_ENDED, transition, _ended_data(transition))
        self._async_notify_done(transition)

    @callback
    def _async_throttle_changed(self) -> None:
        """Publish a change to the throttle state: its timer, state, and storage."""
        self._async_update_timers()
        self.async_write_ha_state()
        self._persist()

    @callback
    def _async_throttle_due(self, _now: datetime) -> None:
        """End throttling, and send the summary of what was held (spec §9.8).

        The summary of a firing that has ended is final, like a done
        notification; one of a firing that goes on is like a reminder.
        """
        runtime = self._runtime
        throttle = self._throttle
        if (due := runtime.throttle_end_due(throttle)) is None:
            return
        # The timer may run a moment early; throttling ends at its time.
        now = max(dt_util.utcnow(), due)
        if (summary := runtime.throttle_expire(now, throttle)) is None:
            return
        self._context = None
        self._async_update_timers()
        self.async_write_ha_state()
        self._persist()
        if not summary.anything_held:
            return
        firing = runtime.firing
        duration = (
            (now - runtime.firing_since).total_seconds()
            if firing and runtime.firing_since
            else summary.duration_seconds or 0
        )
        self._async_notify(
            REASON_THROTTLE_SUMMARY,
            None,
            self._message_context(REASON_THROTTLE_SUMMARY, duration_seconds=duration),
            message=throttle_summary_message(
                get_phrases(self.hass), summary, now, firing=firing
            ),
            final=not firing and not runtime.latched,
        )

    @callback
    def _async_reminder_due(self, _now: datetime) -> None:
        """Send a reminder, and plan the next one.

        A reminder that a superseding alert is about to make redundant is held
        for it first (spec §8.1), by moving next_reminder; once held, it's sent
        then, or skipped if that alert did fire.
        """
        runtime = self._runtime
        if (
            runtime.state not in (AlertState.ACTIVE, AlertState.LATCHED)
            or runtime.next_reminder is None
        ):
            return
        # The reminder is the alert's own doing, not the last user action's.
        self._context = None
        now = dt_util.utcnow()
        held = self._reminder_held is not None and (
            runtime.next_reminder == self._reminder_held
        )
        self._reminder_held = None
        if not held and (hold := self._reminder_hold(now)) is not None:
            _LOGGER.debug("%s: reminder held until %s", self.entity_id, hold)
            self._reminder_held = runtime.next_reminder = hold
            self._async_update_timers()
            self.async_write_ha_state()
            self._persist()
            return
        self._async_send_reminder(now)
        runtime.plan_reminder(self._reminder_schedule, now)
        self._async_update_timers()
        self.async_write_ha_state()
        self._persist()

    def _reminder_hold(self, now: datetime) -> datetime | None:
        """Return when to send a reminder due now, if it's to be held (§8.1).

        It waits for a superseding alert whose delay_on ends within the
        snooze-end reminder window, and then the debounce, to see whether that
        alert fires. Otherwise, it waits the debounce, as an on notification
        does, for one that fires unannounced. An alert that nothing supersedes,
        or that's already superseded, isn't held.
        """
        supersession = self._supersession
        if self._superseded_by or not supersession.has_superseders(self.entity_id):
            return None
        debounce = self._settings.supersession_debounce
        due = supersession.superseder_due(
            self.entity_id, now + self._settings.snooze_reminder_window
        )
        if due is not None:
            return max(due, now) + debounce
        if debounce > timedelta(0):
            return now + debounce
        return None

    @callback
    def _async_send_reminder(self, now: datetime) -> None:
        """Send a reminder, giving the real firing duration.

        A superseded alert's reminder is skipped; its schedule carries on (§8.1).
        """
        if self._superseded_by:
            _LOGGER.debug("%s: reminder superseded", self.entity_id)
            return
        self._async_notify(
            REASON_REMINDER,
            self._reminder_message,
            self._message_context(
                REASON_REMINDER, duration_seconds=self._reminder_duration(now)
            ),
        )

    def _reminder_duration(self, now: datetime) -> float:
        """Return a reminder's duration: how long the alert has been firing, or
        while latched, how long ago it stopped (spec §10)."""
        runtime = self._runtime
        since = runtime.last_ended if runtime.latched else runtime.firing_since
        return (now - since).total_seconds() if since else 0

    @callback
    def _async_snooze_due(self, _now: datetime) -> None:
        """End the snooze: active again, with the snooze-end reminder rule (§6.2)."""
        runtime = self._runtime
        if runtime.snoozed_until is None:
            return
        self._context = None
        # The timer may run a moment early; the snooze ends at its deadline.
        now = max(dt_util.utcnow(), runtime.snoozed_until)
        if not (changes := runtime.snooze_expire(now)):
            return
        remind = False
        if (anchor := runtime.reminder_anchor) is not None:
            remind, runtime.next_reminder = snooze_end_reminder(
                anchor,
                self._reminder_schedule,
                now,
                self._settings.snooze_reminder_window,
            )
        self._apply_changes(changes)
        if remind:
            self._async_send_reminder(now)

    @callback
    def _async_suspension_due(self, _now: datetime) -> None:
        """Enable a suspended alert: its time is up (spec §6.4)."""
        runtime = self._runtime
        if runtime.disabled_until is None:
            return
        self._context = None
        # The timer may run a moment early; the suspension ends at its time.
        now = max(dt_util.utcnow(), runtime.disabled_until)
        if changes := runtime.suspension_ended(now, awaits_data=self._awaits_data):
            self._apply_changes(changes)
            self._async_inputs_started()

    @callback
    def _async_inputs_started(self) -> None:
        """Start watching the alert's inputs, e.g. when it's enabled."""

    @callback
    def _async_inputs_stopped(self) -> None:
        """Stop watching the alert's inputs, e.g. when it's disabled."""

    @callback
    def _async_replan_reminder(self) -> None:
        """Plan the next reminder afresh, e.g. after the schedule changed."""
        self._runtime.plan_reminder(self._reminder_schedule, dt_util.utcnow())
        self._async_update_timers()

    @callback
    def _async_stop_messages(self) -> None:
        if self._message_tracker is not None:
            self._message_tracker.async_stop()
            self._message_tracker = None
        self._messages = None
        self._message_key = None

    @callback
    def _async_messages_updated(self, messages: Messages) -> None:
        self._messages = messages
        self.async_write_ha_state()

    @callback
    def _async_restored(self) -> None:
        """Prepare the restored (or new) runtime state, before it is saved."""

    @callback
    def _async_trigger_failed(self) -> None:
        """Show the alert as broken: its triggers couldn't be attached (§7.1)."""
        self._attr_available = False
        self.async_write_ha_state()

    @callback
    def async_update_config(self, definition: AlertDefinition) -> None:
        """Apply an edited definition in place, keeping the alert's state.

        A running firing keeps its expiry: a new duration applies from the next
        fire (spec §4.2). But if the alert no longer has a duration at all, any
        pending expiry is cleared, or it would still end the firing unannounced;
        and a firing that had none (a manual alert now ending by itself) runs out
        a duration after the edit, since every firing with a duration must.
        """
        self._configure(definition)
        if self.hass is not None:
            self._supersession.async_invalidate()
        # Only a generated alert follows a change: a fixed alert's registry values
        # are edited in place by its form, and the stored ones were applied once.
        if (
            self.hass is not None
            and definition.generator is not None
            and self._applied_placement != definition.placement
        ):
            async_follow_placement(
                self.hass,
                self.entity_id,
                self._applied_placement,
                definition.placement,
            )
        self._applied_placement = definition.placement
        if not self._has_duration:
            self._runtime.event_expires = None
        elif self._runtime.firing and self._runtime.event_expires is None:
            self._runtime.event_expires = dt_util.utcnow() + self._duration
        if not self._latching and self._runtime.release_latch():
            # No longer kept until acknowledged: released, with no
            # acknowledgement recorded (spec §10).
            _LOGGER.info("%s: released; it no longer latches", self.entity_id)
        self._async_replan_reminder()
        # Edited triggers may now attach: if they still can't, the watcher says so
        # again once the kind re-attaches them.
        self._attr_available = True
        self.async_write_ha_state()
        self._persist()

    @callback
    def async_settings_changed(self) -> None:
        """React to a change in the global defaults: groups and reminders."""
        self._async_replan_reminder()
        self.async_write_ha_state()
        self._persist()

    async def async_fire(self, data: dict[str, Any] | None = None) -> None:
        """Fire the alert: only manual alerts can be fired by action (R2)."""
        raise self._not_manual()

    async def async_dismiss(self) -> None:
        """Dismiss the alert: only manual alerts can be dismissed."""
        raise self._not_manual()

    async def async_ack(self) -> None:
        """Acknowledge the alert, or make a snooze a lasting acknowledgement.

        A latched alert is released, and passes the acknowledgement on to the
        latched alerts superseding it (spec §10).
        """
        self._require_acknowledgeable()
        if (transition := self._runtime.ack(dt_util.utcnow(), self._user_id)) is None:
            _LOGGER.debug("%s: ack ignored; not active or snoozed", self.entity_id)
            return
        self._apply(EVENT_ACKED, transition)
        if transition.old_state is AlertState.LATCHED:
            self._supersession.async_latch_acked(self)

    async def async_snooze(self, duration: timedelta) -> None:
        """Acknowledge the alert for a while (spec §6.2)."""
        self._require_acknowledgeable()
        now = dt_util.utcnow()
        if not (changes := self._runtime.snooze(now, now + duration, self._user_id)):
            _LOGGER.debug("%s: snooze ignored; not firing", self.entity_id)
            return
        self._apply_changes(
            changes, {Change.SNOOZED: {ATTR_SNOOZED_UNTIL: self._runtime.snoozed_until}}
        )

    async def async_unack(self) -> None:
        """Remove the alert's acknowledgement."""
        if (transition := self._runtime.unack(dt_util.utcnow(), self._user_id)) is None:
            _LOGGER.debug("%s: unack ignored; not acknowledged", self.entity_id)
            return
        # Reminders resume on the firing's original schedule (spec §6.1, §6.2).
        self._runtime.plan_reminder(self._reminder_schedule, dt_util.utcnow())
        self._apply(EVENT_UNACKED, transition)

    async def async_disable(self) -> None:
        """Disable the alert until it's enabled again (spec §6.3)."""
        self._async_disable(None)

    async def async_suspend(
        self, duration: timedelta | None = None, until: datetime | None = None
    ) -> None:
        """Disable the alert for a while, or until a time (spec §6.4).

        A time without a time zone is local time.
        """
        now = dt_util.utcnow()
        end = now + duration if duration is not None else dt_util.as_utc(until)
        if end <= now:
            raise ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key="suspend_in_past",
                translation_placeholders={"entity_id": self.entity_id},
            )
        self._async_disable(end)

    @callback
    def _async_disable(self, until: datetime | None) -> None:
        """Disable or suspend: end any firing, and stop watching the inputs."""
        now = dt_util.utcnow()
        if not (changes := self._runtime.disable(now, self._user_id, until)):
            _LOGGER.debug("%s: disable ignored; already disabled", self.entity_id)
            return
        self._async_inputs_stopped()
        extra = {
            Change.ENDED: next(
                (_ended_data(t) for change, t in changes if change is Change.ENDED),
                {},
            ),
            Change.DISABLED: {ATTR_DISABLED_UNTIL: until},
        }
        self._apply_changes(changes, extra)
        for change, transition in changes:
            if change is Change.ENDED:
                # The done message says it was disabled, not resolved (§6.3).
                self._async_notify_done(transition)

    async def async_enable(self) -> None:
        """Enable a disabled or suspended alert, starting from scratch (§6.3)."""
        now = dt_util.utcnow()
        if not (
            changes := self._runtime.enable(
                now, self._user_id, awaits_data=self._awaits_data
            )
        ):
            _LOGGER.debug("%s: enable ignored; not disabled", self.entity_id)
            return
        self._apply_changes(changes)
        self._async_inputs_started()

    async def async_button_tapped(self, key: str, context: Context) -> None:
        """Handle a tap on one of the alert's notification buttons (spec §9.11).

        Acknowledge and Snooze do nothing unless the alert can be acknowledged
        now; a custom button runs its action whatever the alert's state. The
        context is the tap's, so the user who tapped is recorded.
        """
        if key in (BUTTON_ACK, BUTTON_SNOOZE):
            if not self._acknowledgeable:
                _LOGGER.info("%s: button ignored; not acknowledgeable", self.entity_id)
                return
            self.async_set_context(context)
            if key == BUTTON_ACK:
                await self.async_ack()
            else:
                await self.async_snooze(self.button_snooze)
            return
        button = next(
            (b for b in self._custom_buttons if custom_button_key(b) == key), None
        )
        if button is None:
            _LOGGER.info(
                "%s: tapped a notification button it no longer has", self.entity_id
            )
            return
        await self._async_run_button(button, context)

    async def async_press_button(self, label: str) -> None:
        """Press one of the alert's custom buttons by its label, as the main card
        does (spec §13.1, §16): only that button's configured action runs, as the
        user who pressed it (the action call's context), whatever the alert's
        state."""
        button = next(
            (b for b in self._custom_buttons if b[CONF_LABEL] == label), None
        )
        if button is None:
            raise ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key="no_such_button",
                translation_placeholders={
                    "entity_id": self.entity_id,
                    "label": label,
                },
            )
        await self._async_run_button(button, self._context or Context())

    async def _async_run_button(
        self, button: dict[str, Any], context: Context
    ) -> None:
        """Run a custom button's action sequence as the user in context.

        Its templates get the variables describing the alert, a generated
        alert's target among them (spec §9.11).
        """
        label = button[CONF_LABEL]
        try:
            sequence = await async_validate_actions_config(
                self.hass, cv.SCRIPT_SCHEMA(button[CONF_ACTION])
            )
            script = Script(
                self.hass, sequence, f"{self.name}: {label}", DOMAIN, logger=_LOGGER
            )
            await script.async_run(
                run_variables=alert_variables(
                    self.hass,
                    name=str(self.name),
                    entity_id=self.entity_id,
                    priority=self._priority,
                    icon=self.icon,
                    subject_entity=self.subject_entity,
                    extra=self._variables,
                ),
                context=Context(user_id=context.user_id, parent_id=context.id),
            )
        except (HomeAssistantError, vol.Invalid) as err:
            _LOGGER.warning(
                "%s: the %s button's action failed: %s", self.entity_id, label, err
            )

    @callback
    def _async_start_firing(self, data: dict[str, Any] | None, data_attr: str) -> None:
        """Fire a manual or event alert, or fire it again if it is already firing.

        With a duration, the firing runs for it from now. data is the firing's
        fire data, and goes in the fired event as data_attr.
        """
        now = dt_util.utcnow()
        if (duration := self._duration) is not None:
            transition = self._runtime.fire_event(now, data, duration)
        else:
            transition = self._runtime.fire(now, data)
        pre_acked = None
        if transition.old_state not in (AlertState.ACTIVE, AlertState.ACK):
            # A new firing, including one from the latch (spec §10).
            pre_acked = self._pre_ack_new_firing(now)
            self._runtime.plan_reminder(self._reminder_schedule, now)
        self._apply(
            EVENT_FIRED,
            transition,
            {ATTR_FIRE_COUNT: transition.fire_count, data_attr: data},
        )
        self._announce_pre_ack(pre_acked)
        # Firing again sends the on message again, unless it's been acknowledged:
        # the acknowledgement is kept so that repeats don't nag (spec §4.2, §4.3). A
        # pre-acknowledged firing sends none either (§8.3).
        if self._runtime.state is AlertState.ACTIVE:
            self._async_notify_on()

    def _announce_pre_ack(self, pre_acked: list[str] | None) -> None:
        """Fire _acked for a firing that started pre-acknowledged (spec §11.3)."""
        if pre_acked:
            self._fire_event(
                EVENT_ACKED,
                AlertState.ACTIVE,
                {ATTR_PRE_ACKED_BY: self._supersession.entity_ids(pre_acked)},
            )

    @property
    def _user_id(self) -> str | None:
        """Return the user behind the action being handled, if any."""
        return self._context.user_id if self._context else None

    def _require_acknowledgeable(self) -> None:
        if not self._acknowledgeable:
            raise ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key="not_acknowledgeable",
                translation_placeholders={"entity_id": self.entity_id},
            )

    def _not_manual(self) -> ServiceValidationError:
        return ServiceValidationError(
            translation_domain=DOMAIN,
            translation_key="not_manual",
            translation_placeholders={"entity_id": self.entity_id},
        )

    def _apply(
        self,
        event_type: str,
        transition: Transition,
        extra: dict[str, Any] | None = None,
    ) -> None:
        """Publish an applied transition: state, storage, and event."""
        self._async_update_timers()
        self.async_write_ha_state()
        self._persist()
        self._fire_event(event_type, transition.old_state, extra)

    def _apply_changes(
        self,
        changes: list[tuple[Change, Transition]],
        extra: dict[Change, dict[str, Any]] | None = None,
    ) -> None:
        """Publish applied changes: state and storage once, then each event."""
        self._async_update_timers()
        self.async_write_ha_state()
        self._persist()
        for change, transition in changes:
            self._fire_event(
                _CHANGE_EVENTS[change], transition.old_state, (extra or {}).get(change)
            )

    def _persist(self) -> None:
        assert self.unique_id is not None
        self._store.set_alert(
            self.unique_id,
            {
                "entity_id": self.entity_id,
                ATTR_NAME: self.name,
                ATTR_KIND: self._kind,
                ATTR_PRIORITY: self._priority,
                "runtime": self._runtime.to_dict(),
                "labelled": self._labelled,
                "placed": self._placed,
                # A generated alert's, so that the registry isn't touched again at
                # startup, when its definition is rebuilt from what was stored.
                "placement": (
                    {
                        CONF_AREA_ID: placement.area_id,
                        CONF_LABELS: sorted(placement.labels),
                    }
                    if (placement := self._definition.placement) is not None
                    else None
                ),
                "assist_exposed": self._assist_exposed,
                "proxies_exposed": sorted(self.proxies_exposed),
                # A generated alert's generator and target (spec §12.3).
                **(
                    {
                        "generator": definition.generator,
                        "target": definition.target,
                    }
                    if (definition := self._definition).generator
                    else {}
                ),
            },
        )

    def _fire_event(
        self,
        event_type: str,
        old_state: str | None,
        extra: dict[str, Any] | None = None,
    ) -> None:
        """Fire an Alert Redux event carrying the common data (spec §11.3)."""
        self.hass.bus.async_fire(
            event_type,
            {
                "entity_id": self.entity_id,
                ATTR_NAME: self.name,
                ATTR_PRIORITY: self._priority,
                ATTR_KIND: self._kind,
                ATTR_OLD_STATE: old_state,
                ATTR_NEW_STATE: self.state,
                ATTR_USER_ID: self._user_id,
                **(extra or {}),
            },
            context=self._context,
        )


class ManualAlertEntity(AlertEntity):
    """An alert fired and dismissed by action (spec §4.3).

    It stays firing until it's dismissed, or, if it's set to end by itself, for
    a duration, like an event alert.
    """

    _unrecorded_attributes = AlertEntity._unrecorded_attributes | frozenset(
        {ATTR_FIRE_DATA}
    )

    def _configure(self, definition: AlertDefinition) -> None:
        super()._configure(definition)
        data = definition.data
        self._user_dismissable: bool = data.get(CONF_USER_DISMISSABLE, False)
        self._has_duration = data.get(CONF_ENDS_BY_ITSELF, False)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Add whether the card can dismiss the alert, and the fire data."""
        return super().extra_state_attributes | {
            ATTR_USER_DISMISSABLE: self._user_dismissable,
            ATTR_FIRE_DATA: self._runtime.fire_data,
        }

    async def async_fire(self, data: dict[str, Any] | None = None) -> None:
        """Fire a manual alert, or fire it again if it is already firing."""
        if self._runtime.disabled:
            # A disabled alert can't fire (spec §6.3).
            _LOGGER.debug("%s: fire ignored; disabled", self.entity_id)
            return
        self._async_start_firing(data, ATTR_FIRE_DATA)

    async def async_dismiss(self) -> None:
        """Dismiss a firing manual alert.

        A latching alert latches only if no user dismissed it: a person
        dismissing it has seen it, an automation hasn't (spec §10).
        """
        if (
            transition := self._runtime.end(
                dt_util.utcnow(),
                EndReason.DISMISSED,
                latching=self._latching and self._user_id is None,
            )
        ) is None:
            _LOGGER.debug("%s: dismiss ignored; not firing", self.entity_id)
            return
        # A latched alert's reminders carry on (spec §10).
        self._runtime.plan_reminder(self._reminder_schedule, dt_util.utcnow())
        self._apply(EVENT_ENDED, transition, _ended_data(transition))
        self._async_notify_done(transition)


class ConditionAlertEntity(AlertEntity):
    """An alert that fires while its condition holds (spec §4.1).

    Sources report the inputs, or that they have no data; each kind's rule turns
    them into the condition (_judge), the runtime applies the delays and the
    no-data grace period, and this entity keeps one timer for the runtime's next
    deadline.
    """

    _unrecorded_attributes = AlertEntity._unrecorded_attributes | frozenset(
        {
            ATTR_TEMPLATE,
            ATTR_CONDITION,
            ATTR_VALUE_TEMPLATE,
            ATTR_MINIMUM,
            ATTR_MAXIMUM,
            ATTR_VALUE,
            ATTR_ON_TEMPLATE,
            ATTR_ON_TRIGGERS,
            ATTR_OFF_TEMPLATE,
            ATTR_OFF_TRIGGERS,
        }
    )

    _awaits_data = True

    def __init__(
        self, definition: AlertDefinition, store: AlertStore, settings: Settings
    ) -> None:
        """Initialize the alert from its definition."""
        self._sources: SourceSet | None = None
        self._results: dict[str, tuple[Any, list[str]]] | None = None
        self._watchers: list[TriggerWatcher] = []
        self._deadline_timer = PointTimer(self._async_timer)
        self._startup_timer = PointTimer(self._async_startup_done)
        super().__init__(definition, store, settings)

    def _configure(self, definition: AlertDefinition) -> None:
        super()._configure(definition)
        data = definition.data
        # The state kind's entity, the threshold kind's value entity, or the
        # alert state kind's alert.
        self._source_entity: str | None = (
            data.get(CONF_ENTITY_ID) or data.get(CONF_ALERT) or None
        )
        self._target_state: str | None = data.get(CONF_TARGET_STATE)
        self._alert_states: list[str] = list(data.get(CONF_ALERT_STATES) or [])
        self._template: str | None = data.get(CONF_TEMPLATE)
        self._attribute: str | None = data.get(CONF_ATTRIBUTE) or None
        self._value_template: str | None = data.get(CONF_VALUE_TEMPLATE) or None
        self._minimum: str | None = data.get(CONF_MINIMUM) or None
        self._maximum: str | None = data.get(CONF_MAXIMUM) or None
        self._hysteresis = float(data.get(CONF_HYSTERESIS) or 0)
        self._on_template: str | None = data.get(CONF_ON_TEMPLATE) or None
        self._on_triggers: list[dict[str, Any]] = list(data.get(CONF_ON_TRIGGERS) or [])
        self._off_template: str | None = data.get(CONF_OFF_TEMPLATE) or None
        self._off_triggers: list[dict[str, Any]] = list(
            data.get(CONF_OFF_TRIGGERS) or []
        )
        self._sides = OnOffSides(
            on_template=self._on_template is not None,
            on_trigger=bool(self._on_triggers),
            off_template=self._off_template is not None,
            off_trigger=bool(self._off_triggers),
        )
        self._condition: str | None = data.get(CONF_CONDITION) or None
        self._delay_on = to_timedelta(data.get(CONF_DELAY_ON))
        self._delay_off = to_timedelta(data.get(CONF_DELAY_OFF))
        self._no_data_grace = to_timedelta(data.get(CONF_NO_DATA_GRACE))

    @property
    def subject_entity(self) -> str | None:
        """Return the explicit subject, or else the state, value, or alert entity."""
        return self._explicit_subject or self._source_entity

    @property
    def references(self) -> list[str]:
        """Add the alert state kind's watched alert (§12.4)."""
        references = super().references
        if self._kind is AlertKind.ALERT_STATE and self._source_entity:
            references.append(self._source_entity)
        return references

    @property
    def _timing(self) -> Timing:
        grace = self._no_data_grace
        return Timing(
            delay_on=self._delay_on or timedelta(0),
            delay_off=self._delay_off or timedelta(0),
            no_data_grace=self._settings.no_data_grace if grace is None else grace,
        )

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Add the condition's configuration and current evaluation."""
        runtime = self._runtime
        timing = self._timing
        attributes = super().extra_state_attributes
        if self._kind is AlertKind.STATE:
            attributes[ATTR_SOURCE_ENTITY] = self._source_entity
            attributes[ATTR_TARGET_STATE] = self._target_state
        elif self._kind is AlertKind.ALERT_STATE:
            attributes[ATTR_SOURCE_ENTITY] = self._source_entity
            attributes[ATTR_TARGET_STATES] = self._alert_states
        elif self._kind is AlertKind.THRESHOLD:
            reading = (
                self._results.get("main", (None, []))[0] if self._results else None
            )
            attributes |= {
                ATTR_SOURCE_ENTITY: self._source_entity,
                ATTR_ATTRIBUTE: self._attribute,
                ATTR_VALUE_TEMPLATE: self._value_template,
                ATTR_MINIMUM: self._minimum,
                ATTR_MAXIMUM: self._maximum,
                ATTR_HYSTERESIS: self._hysteresis,
                ATTR_VALUE: reading.value if isinstance(reading, Reading) else None,
            }
        elif self._kind is AlertKind.ON_OFF:
            attributes |= {
                ATTR_ON_TEMPLATE: self._on_template,
                ATTR_ON_TRIGGERS: self._on_triggers,
                ATTR_OFF_TEMPLATE: self._off_template,
                ATTR_OFF_TRIGGERS: self._off_triggers,
            }
        else:
            attributes[ATTR_TEMPLATE] = self._template
        attributes |= {
            ATTR_CONDITION: self._condition,
            ATTR_DELAY_ON: timing.delay_on.total_seconds(),
            ATTR_DELAY_OFF: timing.delay_off.total_seconds(),
            ATTR_NO_DATA_GRACE: timing.no_data_grace.total_seconds(),
            ATTR_NO_DATA_SINCE: runtime.no_data_since,
            ATTR_MISSING_INPUTS: runtime.missing_inputs,
            ATTR_DELAY_ON_UNTIL: runtime.delay_on_until,
            ATTR_DELAY_OFF_UNTIL: runtime.delay_off_until,
            ATTR_NO_DATA_GRACE_UNTIL: runtime.no_data_grace_until(timing),
        }
        return attributes

    @callback
    def _async_restored(self) -> None:
        """Count as having no data until the inputs report (spec §15.3).

        A disabled alert has nothing to wait for.
        """
        if not self._runtime.disabled:
            self._runtime.await_data(dt_util.utcnow())

    async def async_added_to_hass(self) -> None:
        """Start watching, after the startup delay if HA is starting."""
        await super().async_added_to_hass()
        startup_until: datetime | None = self.hass.data[DOMAIN].get(DATA_STARTUP_UNTIL)
        if startup_until is not None and dt_util.utcnow() < startup_until:
            self._startup_timer.at(self.hass, startup_until)
        else:
            self._async_inputs_started()

    @callback
    def _async_startup_done(self, _now: datetime) -> None:
        self._async_inputs_started()

    @callback
    def _async_inputs_started(self) -> None:
        """Start watching the condition, unless disabled or still starting up."""
        if not self._runtime.disabled and not self._startup_timer.pending:
            self._async_start_source()

    @callback
    def _async_inputs_stopped(self) -> None:
        self._async_stop_source()
        self._results = None

    async def async_will_remove_from_hass(self) -> None:
        """Stop watching the condition."""
        await super().async_will_remove_from_hass()
        self._startup_timer.cancel()
        self._async_stop_source()

    @callback
    def async_update_config(self, definition: AlertDefinition) -> None:
        """Apply an edited definition: re-subscribe, and restart pending delays
        unless only the name or template variables changed.

        The firing (if any) carries on if the new condition holds; otherwise
        delay_off runs from now.
        """
        # A generated alert renamed with its target keeps its pending delays:
        # restarting them would hold back an alert about to fire (spec §12.3).
        same_condition = definition.data == self._definition.data
        self._async_stop_source()
        self._configure(definition)
        if not same_condition:
            self._runtime.delay_on_until = None
            self._runtime.delay_off_until = None
        super().async_update_config(definition)
        self._async_inputs_started()

    @callback
    def async_settings_changed(self) -> None:
        """Re-evaluate: the default grace period may have changed."""
        super().async_settings_changed()
        self._async_evaluate()

    def _build_sources(self) -> dict[str, Source]:
        """Return the kind's sources, by name, plus the extra condition's."""
        sources: dict[str, Source] = {}
        if self._kind is AlertKind.STATE:
            assert self._source_entity is not None
            assert self._target_state is not None
            sources["main"] = StateSource(
                self.hass, self._source_entity, [self._target_state]
            )
        elif self._kind is AlertKind.ALERT_STATE:
            assert self._source_entity is not None
            sources["main"] = StateSource(
                self.hass, self._source_entity, self._alert_states
            )
        elif self._kind is AlertKind.THRESHOLD:
            value = self._value_template or value_template(
                str(self._source_entity), self._attribute
            )
            sources["main"] = ThresholdSource(
                self.hass,
                value,
                self._minimum,
                self._maximum,
                f"{self.entity_id} threshold",
                self._variables,
            )
        elif self._kind is AlertKind.ON_OFF:
            for side, template in (
                ("on", self._on_template),
                ("off", self._off_template),
            ):
                if template is not None:
                    sources[side] = TemplateSource(
                        self.hass,
                        template,
                        f"{self.entity_id} {side} template",
                        self._variables,
                    )
        else:
            assert self._template is not None
            sources["main"] = TemplateSource(
                self.hass, self._template, f"{self.entity_id} template", self._variables
            )
        if self._condition:
            sources["condition"] = TemplateSource(
                self.hass,
                self._condition,
                f"{self.entity_id} condition",
                self._variables,
            )
        return sources

    @callback
    def _async_start_source(self) -> None:
        sources = self._build_sources()
        self._sources = SourceSet(sources)
        self._results = None
        if self._kind is AlertKind.ON_OFF:
            for side, triggers in (
                ("on", self._on_triggers),
                ("off", self._off_triggers),
            ):
                if triggers:
                    watcher = TriggerWatcher(
                        self.hass,
                        triggers,
                        f"{self.entity_id} {side} trigger",
                        self._make_pulse(side),
                        self._async_trigger_failed,
                    )
                    self._watchers.append(watcher)
                    watcher.async_start(None)
        if sources:
            self._sources.async_start(self._async_sources_updated)
        else:
            # Triggers alone: there's nothing to wait for.
            self._async_sources_updated({})

    @callback
    def _async_stop_source(self) -> None:
        if self._sources is not None:
            self._sources.async_stop()
            self._sources = None
        for watcher in self._watchers:
            watcher.async_stop()
        self._watchers = []
        self._deadline_timer.cancel()

    @callback
    def _async_sources_updated(self, results: dict[str, tuple[Any, list[str]]]) -> None:
        # A threshold alert shows its value, which can change without the state.
        value_changed = self._kind is AlertKind.THRESHOLD and (
            self._results or {}
        ).get("main") != results.get("main")
        self._results = results
        self._async_evaluate(write=value_changed)

    def _make_pulse(
        self, side: str
    ) -> Callable[[dict[str, Any], Context | None], None]:
        @callback
        def _pulse(_trigger: dict[str, Any], _context: Context | None) -> None:
            """An on/off side's trigger fired: it counts if its template is true."""
            template = self._on_template if side == "on" else self._off_template
            results = self._results or {}
            if template is not None and results.get(side, (None, []))[0] is not True:
                return
            self._runtime.on_off_pulse(side)
            self._async_evaluate()

        return _pulse

    def _judge(
        self, results: dict[str, tuple[Any, list[str]]]
    ) -> tuple[bool | None, list[str]]:
        """Return the condition from the sources' results, and the missing inputs.

        The extra condition is ANDed in; either having no data means no data
        (spec §4.1, §4.4).
        """
        runtime = self._runtime
        if self._kind is AlertKind.ON_OFF:
            on, on_missing = results.get("on", (None, []))
            off, off_missing = results.get("off", (None, []))
            main = runtime.on_off_condition(self._sides, on, off)
            missing = off_missing if runtime.firing else on_missing
        elif self._kind is AlertKind.THRESHOLD:
            reading, missing = results["main"]
            main = (
                None
                if reading is None
                else threshold_holds(reading, self._hysteresis, runtime.firing)
            )
        else:
            main, missing = results["main"]
        if "condition" not in results:
            return main, missing if main is None else []
        condition, condition_missing = results["condition"]
        if main is None or condition is None:
            return None, sorted(
                set(missing if main is None else [])
                | set(condition_missing if condition is None else [])
            )
        return main and condition, []

    @callback
    def _async_timer(self, _now: datetime) -> None:
        self._async_evaluate()

    @callback
    def _async_evaluate(self, write: bool = False) -> None:
        """Apply the latest results, publish any changes, and set the next timer.

        write forces the state to be written, e.g. for a changed attribute.
        """
        if self._results is None or self._runtime.disabled:
            return
        # Changes here are the alert's own, not those of the last user action.
        self._context = None
        timing = self._timing
        before = self._runtime.to_dict()
        now = dt_util.utcnow()
        condition, missing = self._judge(self._results)
        was_missing = list(self._runtime.missing_inputs)
        changes = self._runtime.evaluate(
            condition, missing, now, timing, latching=self._latching
        )
        pre_acked = None
        if any(change is Change.FIRED for change, _ in changes):
            pre_acked = self._pre_ack_new_firing(now)
            self._runtime.plan_reminder(self._reminder_schedule, now)
            if self._kind is AlertKind.ON_OFF:
                self._runtime.on_off_fired()
        if any(change is Change.ENDED for change, _ in changes):
            # A latched alert's reminders carry on (spec §10).
            self._runtime.plan_reminder(self._reminder_schedule, now)
            if self._kind is AlertKind.ON_OFF:
                self._runtime.on_off_ended()

        self._deadline_timer.at(self.hass, self._runtime.next_deadline(timing))

        if changes or self._runtime.to_dict() != before:
            self._async_update_timers()
            self.async_write_ha_state()
            self._persist()
        elif write:
            self.async_write_ha_state()
        for change, transition in changes:
            if change is Change.FIRED:
                self._fire_event(
                    EVENT_FIRED,
                    transition.old_state,
                    {ATTR_FIRE_COUNT: transition.fire_count},
                )
                self._announce_pre_ack(pre_acked)
                if self._runtime.state is AlertState.ACTIVE:
                    self._async_notify_on()
            elif change is Change.ENDED:
                self._fire_event(
                    EVENT_ENDED, transition.old_state, _ended_data(transition)
                )
                self._async_notify_done(transition)
            elif change is Change.DATA_RESTORED:
                self._fire_event(
                    EVENT_DATA_RESTORED,
                    transition.old_state,
                    {ATTR_MISSING_INPUTS: was_missing},
                )
            else:
                self._fire_event(
                    EVENT_NO_DATA,
                    transition.old_state,
                    {ATTR_MISSING_INPUTS: self._runtime.missing_inputs},
                )


class EventAlertEntity(AlertEntity):
    """An alert fired by a trigger or a bus event, for a duration (spec §4.2).

    Both kinds share this engine: a bus event alert is a trigger alert with an event
    trigger (F23). The trigger's variables are the firing's fire data, available
    to message templates as trigger.
    """

    _unrecorded_attributes = AlertEntity._unrecorded_attributes | frozenset(
        {ATTR_TRIGGER_DATA, ATTR_TRIGGERS, ATTR_EVENT_DATA, ATTR_CONDITION}
    )
    _has_duration = True
    _fire_data_is_trigger = True

    def __init__(
        self, definition: AlertDefinition, store: AlertStore, settings: Settings
    ) -> None:
        """Initialize the alert from its definition."""
        self._watcher: TriggerWatcher | None = None
        super().__init__(definition, store, settings)

    def _configure(self, definition: AlertDefinition) -> None:
        super()._configure(definition)
        data = definition.data
        self._event_type: str | None = data.get(CONF_EVENT_TYPE)
        self._event_data: dict[str, Any] | None = data.get(CONF_EVENT_DATA) or None
        if self._kind is AlertKind.EVENT:
            assert self._event_type is not None
            self._triggers = bus_event_trigger(self._event_type, self._event_data)
        else:
            self._triggers = list(data[CONF_TRIGGERS])
        self._condition: str | None = data.get(CONF_CONDITION) or None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Add the trigger configuration, and the latest trigger."""
        attributes = super().extra_state_attributes
        if self._kind is AlertKind.EVENT:
            attributes[ATTR_EVENT_TYPE] = self._event_type
            attributes[ATTR_EVENT_DATA] = self._event_data
        else:
            attributes[ATTR_TRIGGERS] = self._triggers
        attributes |= {
            ATTR_CONDITION: self._condition,
            ATTR_TRIGGER_DATA: self._runtime.fire_data,
        }
        return attributes

    async def async_added_to_hass(self) -> None:
        """Resume the restored firing (spec §15.1), and start watching the triggers."""
        await super().async_added_to_hass()
        self._async_inputs_started()

    async def async_will_remove_from_hass(self) -> None:
        """Stop watching the triggers, and the duration."""
        await super().async_will_remove_from_hass()
        self._async_stop_watcher()

    @callback
    def async_update_config(self, definition: AlertDefinition) -> None:
        """Apply an edited definition, re-attaching the triggers.

        A running firing keeps its expiry: a new duration applies from the next
        fire.
        """
        self._async_stop_watcher()
        super().async_update_config(definition)
        self._async_inputs_started()

    @callback
    def _async_inputs_started(self) -> None:
        """Attach the triggers, unless disabled."""
        if not self._runtime.disabled:
            self._async_start_watcher()

    @callback
    def _async_inputs_stopped(self) -> None:
        self._async_stop_watcher()

    @callback
    def _async_start_watcher(self) -> None:
        self._attr_available = True
        self._watcher = TriggerWatcher(
            self.hass,
            self._triggers,
            f"{self.entity_id} trigger",
            self._async_triggered,
            self._async_trigger_failed,
        )
        self._watcher.async_start(self.hass.data[DOMAIN].get(DATA_STARTUP_UNTIL))

    @callback
    def _async_stop_watcher(self) -> None:
        if self._watcher is not None:
            self._watcher.async_stop()
            self._watcher = None

    @callback
    def _async_triggered(
        self, trigger: dict[str, Any], context: Context | None
    ) -> None:
        """Fire, or fire again, if the condition allows."""
        if self._runtime.disabled:
            return
        if self._condition and not self._condition_allows(trigger):
            _LOGGER.debug("%s: triggered, but the condition is false", self.entity_id)
            return
        # The firing is the alert's own doing, not the last user action's.
        self._context = None
        self._async_start_firing(trigger, ATTR_TRIGGER_DATA)

    def _condition_allows(self, trigger: dict[str, Any]) -> bool:
        """Judge the condition at the moment of the trigger.

        A condition with no data doesn't stop the alert: a broken condition must
        never silence it (spec §4.2).
        """
        assert self._condition is not None
        try:
            result: Any = Template(self._condition, self.hass).async_render(
                {"trigger": trigger}
            )
        except TemplateError as err:
            result = err
        value = template_truth(result)
        if value is None:
            _LOGGER.warning(
                "%s: condition has no data (result: %r); firing anyway",
                self.entity_id,
                result,
            )
            return True
        return value


def _ended_data(transition: Transition) -> dict[str, Any]:
    return {
        ATTR_FIRE_COUNT: transition.fire_count,
        ATTR_DURATION_SECONDS: transition.duration_seconds,
        ATTR_REASON: transition.reason,
    }
