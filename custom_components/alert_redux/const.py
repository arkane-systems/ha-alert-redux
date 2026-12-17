"""Constants for the Alert Redux integration."""

from __future__ import annotations

from datetime import timedelta
from enum import StrEnum

DOMAIN = "alert_redux"

# The bundled Lovelace card(s). The bundle is built from frontend/ at the repo root
# and committed under custom_components/alert_redux/frontend/ so that a plain HACS
# install ships it; the integration serves it and registers it as a resource.
CARD_FILENAME = "alert-redux-card.js"
CARD_URL_BASE = f"/{DOMAIN}/frontend"
CARD_URL = f"{CARD_URL_BASE}/{CARD_FILENAME}"

# hass.data[DOMAIN] keys.
DATA_COMPONENT = "component"
DATA_STORE = "store"
DATA_SETTINGS = "settings"
DATA_ADD_ENTITIES = "add_entities"
DATA_ENTITIES = "entities"
DATA_SUBENTRIES = "subentries"
DATA_OPTIONS = "options"
DATA_STARTUP_UNTIL = "startup_until"
DATA_LABEL = "label"
DATA_NOTIFIER = "notifier"
DATA_GROUPS = "groups"
DATA_SUPERSESSION = "supersession"
DATA_SUMMARY = "summary"
DATA_GENERATORS = "generators"
DATA_GENERATOR_SUBENTRIES = "generator_subentries"
DATA_ADD_SENSORS = "add_sensors"
DATA_PROXIES = "proxies"

# The label applied to every alert (spec §11.5).
ALERTS_LABEL_NAME = "Alert Redux"
ALERTS_LABEL_ICON = "mdi:alert-rhombus"

# Persistent alert state (spec §15.1).
STORAGE_KEY = DOMAIN
STORAGE_VERSION = 1
STORAGE_MINOR_VERSION = 1
STORAGE_SAVE_DELAY = 1  # seconds
# The notifier module's own store: its retry queue (spec §15.2).
NOTIFIER_STORAGE_KEY = f"{DOMAIN}.notifier"


class Priority(StrEnum):
    """Alert priority, highest first (spec §5)."""

    EMERGENCY = "emergency"
    CRITICAL = "critical"
    WARNING = "warning"
    NOTICE = "notice"
    INFORMATIONAL = "informational"

    @property
    def rank(self) -> int:
        """Return 0 for the highest priority, increasing as priority falls."""
        return list(Priority).index(self)

    @property
    def urgency(self) -> int:
        """Return the notifier's urgency: 0 for the lowest priority, increasing
        as priority rises (spec §9.9)."""
        return len(Priority) - 1 - self.rank


# The iOS interruption level that mobile notifications of the higher priorities
# are sent with, so they get through Focus and silent modes (spec §9.3).
INTERRUPTION_LEVELS: dict[Priority, str] = {
    Priority.EMERGENCY: "critical",
    Priority.CRITICAL: "time-sensitive",
}

DEFAULT_PRIORITY_ICONS: dict[Priority, str] = {
    Priority.EMERGENCY: "mdi:alarm-light",
    Priority.CRITICAL: "mdi:alert-octagon",
    Priority.WARNING: "mdi:alert",
    Priority.NOTICE: "mdi:alert-circle-outline",
    Priority.INFORMATIONAL: "mdi:information-outline",
}


class AlertState(StrEnum):
    """Alert entity states (spec §7.1)."""

    IDLE = "idle"
    ACTIVE = "active"
    ACK = "ack"
    # Stopped firing without being acknowledged, on a latching alert (spec §10).
    LATCHED = "latched"
    NO_DATA = "no_data"
    DISABLED = "disabled"


class AlertKind(StrEnum):
    """Alert kinds (spec §4); more are added in later phases."""

    MANUAL = "manual"
    STATE = "state"
    ON_OFF = "on_off"
    THRESHOLD = "threshold"
    TEMPLATE = "template"
    # Another alert has been in a given state for a while (spec §4.1, F24).
    ALERT_STATE = "alert_state"
    TRIGGER = "trigger"
    # A bus event alert: a trigger alert with an event trigger (spec §4.2, F23).
    EVENT = "event"


CONDITION_KINDS = frozenset(
    {
        AlertKind.STATE,
        AlertKind.ON_OFF,
        AlertKind.THRESHOLD,
        AlertKind.TEMPLATE,
        AlertKind.ALERT_STATE,
    }
)
EVENT_KINDS = frozenset({AlertKind.TRIGGER, AlertKind.EVENT})


class EndReason(StrEnum):
    """Why a firing ended, carried by the ended event."""

    RESOLVED = "resolved"
    DISMISSED = "dismissed"
    NO_DATA = "no_data"
    DISABLED = "disabled"


# Config subentry types.
SUBENTRY_ALERT = "alert"
SUBENTRY_NOTIFIER_GROUP = "notifier_group"
SUBENTRY_GENERATOR = "generator"

# Alert subentry data keys.
CONF_KIND = "kind"
CONF_PRIORITY = "priority"
CONF_ICON = "icon"
CONF_ACKNOWLEDGEABLE = "acknowledgeable"
CONF_USER_DISMISSABLE = "user_dismissable"
# Keep until acknowledged (spec §10).
CONF_LATCHING = "latching"
# Manual alerts: end by itself after a duration, like an event alert (spec §4.3).
CONF_ENDS_BY_ITSELF = "ends_by_itself"
CONF_SUBJECT_ENTITY = "subject_entity"
CONF_ENTITY_ID = "entity_id"
CONF_TARGET_STATE = "target_state"
CONF_TEMPLATE = "template"
CONF_CONDITION = "condition"
CONF_DELAY_ON = "delay_on"
CONF_DELAY_OFF = "delay_off"
CONF_NO_DATA_GRACE = "no_data_grace"
CONF_TRIGGERS = "triggers"
# Threshold alerts: the value (an entity, with an optional attribute, or a
# template), the limits (templates), and the hysteresis.
CONF_ATTRIBUTE = "attribute"
CONF_VALUE_TEMPLATE = "value_template"
CONF_MINIMUM = "minimum"
CONF_MAXIMUM = "maximum"
CONF_HYSTERESIS = "hysteresis"
# On/off alerts: each side is a template, triggers, or both.
CONF_ON_TEMPLATE = "on_template"
CONF_ON_TRIGGERS = "on_triggers"
CONF_OFF_TEMPLATE = "off_template"
CONF_OFF_TRIGGERS = "off_triggers"
CONF_EVENT_TYPE = "event_type"
CONF_EVENT_DATA = "event_data"
CONF_DURATION = "duration"
# Alert state alerts: the watched alert's entity ID, and the states that count.
CONF_ALERT = "alert"
CONF_ALERT_STATES = "alert_states"
# The alerts this one supersedes (spec §8): a list of relationships, each a
# mapping with the superseded alert's entity ID under CONF_ALERT.
CONF_SUPERSEDES = "supersedes"
# Each relationship's propagation (spec §8.2), and the snooze's duration.
CONF_PROPAGATION = "propagation"
# A generator's relationship to another generator: each of its alerts supersedes
# the other generator's alert for the same target (spec §12.3).
CONF_GENERATOR = "generator"
CONF_SNOOZE_DURATION = "snooze_duration"


class Propagation(StrEnum):
    """What acknowledging a superseded alert does to its superseder (spec §8.2)."""

    NONE = "none"
    ACKNOWLEDGE = "acknowledge"
    SNOOZE = "snooze"


CONF_MESSAGE = "message"
CONF_DISPLAY_MESSAGE = "display_message"
CONF_REMINDER_MESSAGE = "reminder_message"
CONF_DONE_MESSAGE = "done_message"
# Notification titles (spec §9.5): templates, the alert's name when empty. An
# empty reminder title is the on title's; an empty done title is the name.
CONF_TITLE = "title"
CONF_REMINDER_TITLE = "reminder_title"
CONF_DONE_TITLE = "done_title"
# Absent: use the default groups; a list (possibly empty): exactly those groups.
CONF_NOTIFIER_GROUPS = "notifier_groups"
# Absent: use the default schedule; a list (possibly empty): minutes between reminders.
CONF_REMINDER_SCHEDULE = "reminder_schedule"
# Form-only fields: the "use the default" checkboxes, and the notifications section.
CONF_USE_DEFAULT_GROUPS = "use_default_groups"
CONF_USE_DEFAULT_REMINDERS = "use_default_reminders"
# Absent: use the default throttle; [count, minutes]: the alert's own; []: none
# (spec §9.8). The form has a checkbox and the two numbers.
CONF_THROTTLE = "throttle"
CONF_USE_DEFAULT_THROTTLE = "use_default_throttle"
CONF_THROTTLE_COUNT = "throttle_count"
CONF_THROTTLE_MINUTES = "throttle_minutes"
# The alert form's sections for notifying (spec §9.4–§9.11): groups, reminders,
# and buttons; throttling; and the titles and messages. Stored flattened.
SECTION_NOTIFICATIONS = "notifications"
SECTION_THROTTLING = "throttling"
SECTION_MESSAGES = "messages"
SECTION_SUPERSESSION = "supersession"
SECTION_VOICE = "voice"
SECTION_PLACEMENT = "placement"

# Voice proxies for Alexa and Google (spec §14.2): a switch, and a snooze button,
# each opted into per alert.
CONF_PROXY_SWITCH = "proxy_switch"
CONF_PROXY_SNOOZE_BUTTON = "proxy_snooze_button"

# Generator subentry data keys (spec §12.3): the alert template's own keys, plus
# the name template and the target criteria. Generators make condition alerts.
CONF_NAME_TEMPLATE = "name_template"
CONF_TARGETS = "targets"
CONF_LABELS = "labels"
CONF_PLACEMENT = "placement"
CONF_AREA_ID = "area_id"
CONF_AREA_FROM_TARGET = "area_from_target"
CONF_AREAS = "areas"
CONF_DOMAINS = "domains"
CONF_DEVICE_CLASSES = "device_classes"
CONF_PATTERN = "pattern"
CONF_EXCLUDE = "exclude"
GENERATOR_KINDS = CONDITION_KINDS
# The variables a generated alert's templates get: the target's entity ID and
# name.
VAR_TARGET = "target"
VAR_TARGET_NAME = "target_name"

# Notifier group subentry data keys (the notifier module's own keys).
CONF_LOUD = "loud"
CONF_ENTITIES = "entities"
CONF_ACTIONS = "actions"
CONF_PERSISTENT = "persistent"
CONF_ACTION = "action"
CONF_DATA = "data"
CONF_TARGET = "target"
# Replacing and clearing (spec §9.10): a legacy action's mobile features, whether
# it keeps its notification when acknowledged, and whether it clears it rather
# than show the done message; and the same for the persistent member.
CONF_MOBILE = "mobile"
CONF_KEEP_ON_ACK = "keep_on_ack"
CONF_CLEAR_WHEN_ENDED = "clear_when_ended"
CONF_PERSISTENT_CLEAR_ON_ACK = "persistent_clear_on_ack"
CONF_PERSISTENT_CLEAR_WHEN_ENDED = "persistent_clear_when_ended"
# Quiet hours (spec §9.9): a loud group's own entity, threshold (a priority, or
# absent for the default), and behaviour; a legacy action's quiet-hours data.
CONF_QUIET_ENTITY = "quiet_entity"
CONF_QUIET_THRESHOLD = "quiet_threshold"
CONF_QUIET_BEHAVIOUR = "quiet_behaviour"
CONF_QUIET_DATA = "quiet_data"
# A legacy action sends the alert's icon to the mobile app (spec §9.3).
CONF_SHOW_ICON = "show_icon"
# The group form's threshold choice that means the default.
QUIET_THRESHOLD_DEFAULT = "default"

# Messages (spec §9.5).
DEFAULT_ON_MESSAGE = "{{ name }} is firing."
DEFAULT_REMINDER_MESSAGE = "{{ name }} is still firing ({{ duration }})."
DEFAULT_DONE_MESSAGE = "{{ name }} stopped firing after {{ duration }}."
DEFAULT_DONE_NO_DATA_MESSAGE = (
    "{{ name }} lost its data; stopped firing after {{ duration }}."
)
# A latched alert's reminder (spec §10), where duration is how long ago it
# stopped firing, and the suffix of the done notification of a firing that
# latched.
DEFAULT_LATCHED_REMINDER_MESSAGE = (
    "{{ name }} stopped firing {{ duration }} ago and hasn't been acknowledged"
    "{% if fire_count > 1 %} (fired {{ fire_count }} times){% endif %}."
)
LATCHED_DONE_SUFFIX = " It's kept until acknowledged."
DEFAULT_DONE_DISABLED_MESSAGE = (
    "{{ name }} was disabled; stopped firing after {{ duration }}."
)
# Throttling (spec §9.8): the marker on the on notification that starts it, and
# the summary sent when it ends. Fixed text, not templates.
THROTTLE_STARTS_MARKER = "[Throttling starts]"
THROTTLE_ENDS_MARKER = "[Throttling ends]"
# The end-of-quiet-hours summary (spec §9.9). Fixed text, not templates.
QUIET_SUMMARY_TITLE = "Quiet hours summary"
QUIET_SUMMARY_HEADING = "While quiet hours were on:"

# Config entry options: the global defaults (spec §12.1).
CONF_STARTUP_DELAY = "startup_delay"
# How long after Home Assistant has started generators wait before removing
# alerts whose targets are missing (spec §12.3).
CONF_GENERATOR_GRACE = "generator_grace"
DEFAULT_GENERATOR_GRACE = timedelta(minutes=5)
DEFAULT_NO_DATA_GRACE = timedelta(minutes=10)
DEFAULT_STARTUP_DELAY = timedelta(0)
CONF_DEFAULT_GROUPS = "default_groups"
CONF_DEFAULT_REMINDER_SCHEDULE = "default_reminder_schedule"
DEFAULT_REMINDER_SCHEDULE: tuple[float, ...] = (10, 20, 30, 60)
CONF_FALLBACK_GROUP = "fallback_group"
# The language Alert Redux writes in (spec §12.5): a language tag, or absent or
# empty for Home Assistant's language.
CONF_LANGUAGE = "language"
# The options form's language choice that means Home Assistant's.
LANGUAGE_DEFAULT = "default"
CONF_RETRY_TIMEOUT = "retry_timeout"
# The default throttle (spec §9.8): [count, minutes], or absent or [] for none.
CONF_DEFAULT_THROTTLE = "default_throttle"
# The global quiet-hours entity and priority threshold (spec §9.9); the options
# form shows them as a section. The same keys as the group's overrides.
SECTION_QUIET_HOURS = "quiet_hours"
DEFAULT_QUIET_THRESHOLD = "warning"
DEFAULT_RETRY_TIMEOUT = timedelta(minutes=5)
# How long a notification's Snooze button snoozes for (spec §9.11); also an
# alert's own setting.
CONF_BUTTON_SNOOZE_DURATION = "button_snooze_duration"
DEFAULT_BUTTON_SNOOZE_DURATION = timedelta(hours=1)
# An alert's custom notification buttons (spec §9.11), each with its label, the
# action it runs (a script sequence), and whether it needs an unlocked device.
CONF_BUTTONS = "buttons"
CONF_LABEL = "label"
CONF_REQUIRE_UNLOCK = "require_unlock"
# The snooze-end reminder rule's window (spec §6.2).
CONF_SNOOZE_REMINDER_WINDOW = "snooze_reminder_window"
DEFAULT_SNOOZE_REMINDER_WINDOW = timedelta(minutes=5)
# Supersession (spec §8.1, §9.7): how long a superseded alert's on notification
# waits for a superseding alert to fire, and how long its done notification waits
# for one to end. Stored as seconds.
CONF_SUPERSESSION_DEBOUNCE = "supersession_debounce"
DEFAULT_SUPERSESSION_DEBOUNCE = timedelta(seconds=0.5)
CONF_DONE_WINDOW = "done_window"
DEFAULT_DONE_WINDOW = timedelta(seconds=5)
# Event alerts' default durations, by priority (spec §4.2, §5): a mapping of
# priority to a duration selector's dict. The options form shows it as a section.
CONF_EVENT_DURATIONS = "event_durations"
DEFAULT_EVENT_DURATIONS: dict[Priority, timedelta] = {
    Priority.EMERGENCY: timedelta(minutes=60),
    Priority.CRITICAL: timedelta(minutes=30),
    Priority.WARNING: timedelta(minutes=15),
    Priority.NOTICE: timedelta(minutes=10),
    Priority.INFORMATIONAL: timedelta(minutes=5),
}

# Repairs issues.
ISSUE_DEFAULT_GROUPS_UNSET = "default_groups_unset"
# One per (referring alert, missing alert): the prefix, then the referring
# alert's subentry ID and the missing alert's object ID (spec §12.4).
ISSUE_BROKEN_REFERENCE = "broken_reference"
# One per (generator, missing generator or alert) (spec §12.3): the prefix, then
# the generator's subentry ID, and the missing generator's subentry ID or the
# missing alert's object ID.
ISSUE_BROKEN_GENERATOR_REFERENCE = "broken_generator_reference"

# Actions (spec §16).
SERVICE_FIRE = "fire"
SERVICE_DISMISS = "dismiss"
SERVICE_ACK = "ack"
SERVICE_UNACK = "unack"
SERVICE_SNOOZE = "snooze"
SERVICE_DISABLE = "disable"
SERVICE_ENABLE = "enable"
SERVICE_SUSPEND = "suspend"
SERVICE_REFRESH_GENERATOR = "refresh_generator"
SERVICE_PRESS_BUTTON = "press_button"
SERVICE_EXPORT = "export"
SERVICE_IMPORT = "import"

ATTR_DATA = "data"
ATTR_UNTIL = "until"
ATTR_DEFINITIONS = "definitions"
ATTR_OVERWRITE = "overwrite"
ATTR_DRY_RUN = "dry_run"

# Events (spec §11.3).
EVENT_FIRED = f"{DOMAIN}_fired"
EVENT_ENDED = f"{DOMAIN}_ended"
EVENT_ACKED = f"{DOMAIN}_acked"
EVENT_UNACKED = f"{DOMAIN}_unacked"
EVENT_SNOOZED = f"{DOMAIN}_snoozed"
EVENT_SNOOZE_EXPIRED = f"{DOMAIN}_snooze_expired"
EVENT_DISABLED = f"{DOMAIN}_disabled"
EVENT_ENABLED = f"{DOMAIN}_enabled"
EVENT_NO_DATA = f"{DOMAIN}_no_data"
EVENT_DATA_RESTORED = f"{DOMAIN}_data_restored"
EVENT_SUPERSEDED = f"{DOMAIN}_superseded"
EVENT_CREATED = f"{DOMAIN}_created"
EVENT_DELETED = f"{DOMAIN}_deleted"
# Every event type, in the spec's order (§11.3).
EVENT_TYPES = (
    EVENT_FIRED,
    EVENT_ENDED,
    EVENT_ACKED,
    EVENT_UNACKED,
    EVENT_SNOOZED,
    EVENT_SNOOZE_EXPIRED,
    EVENT_DISABLED,
    EVENT_ENABLED,
    EVENT_NO_DATA,
    EVENT_DATA_RESTORED,
    EVENT_SUPERSEDED,
    EVENT_CREATED,
    EVENT_DELETED,
)

# Entity attributes and event data (spec §11.1, §11.3).
ATTR_KIND = "kind"
ATTR_PRIORITY = "priority"
ATTR_ACKNOWLEDGEABLE = "acknowledgeable"
ATTR_USER_DISMISSABLE = "user_dismissable"
ATTR_LATCHING = "latching"
ATTR_FIRING_SINCE = "firing_since"
ATTR_LAST_FIRED = "last_fired"
ATTR_LAST_ENDED = "last_ended"
ATTR_FIRE_COUNT = "fire_count"
ATTR_FIRE_DATA = "fire_data"
ATTR_LAST_ACKED = "last_acked"
ATTR_LAST_ACKED_BY = "last_acked_by"
ATTR_LAST_UNACKED = "last_unacked"
ATTR_LAST_UNACKED_BY = "last_unacked_by"
ATTR_SNOOZED_UNTIL = "snoozed_until"
# On the voice proxies (spec §14.2): their alert, and the snooze button's duration.
ATTR_ALERT = "alert"
ATTR_SNOOZE_DURATION = "snooze_duration"
ATTR_LAST_SNOOZED = "last_snoozed"
ATTR_LAST_SNOOZED_BY = "last_snoozed_by"
ATTR_DISABLED_UNTIL = "disabled_until"
ATTR_LAST_DISABLED = "last_disabled"
ATTR_LAST_DISABLED_BY = "last_disabled_by"
ATTR_LAST_ENABLED = "last_enabled"
ATTR_LAST_ENABLED_BY = "last_enabled_by"
ATTR_NAME = "name"
ATTR_OLD_STATE = "old_state"
ATTR_NEW_STATE = "new_state"
ATTR_USER_ID = "user_id"
ATTR_DURATION_SECONDS = "duration_seconds"
ATTR_REASON = "reason"
ATTR_SUBJECT_ENTITY = "subject_entity"
ATTR_SOURCE_ENTITY = "source_entity"
ATTR_TARGET_STATE = "target_state"
ATTR_TEMPLATE = "template"
ATTR_CONDITION = "condition"
ATTR_DELAY_ON = "delay_on"
ATTR_DELAY_OFF = "delay_off"
ATTR_NO_DATA_GRACE = "no_data_grace"
ATTR_NO_DATA_SINCE = "no_data_since"
ATTR_MISSING_INPUTS = "missing_inputs"
ATTR_DELAY_ON_UNTIL = "delay_on_until"
ATTR_DELAY_OFF_UNTIL = "delay_off_until"
ATTR_NO_DATA_GRACE_UNTIL = "no_data_grace_until"
ATTR_MESSAGE = "message"
ATTR_DISPLAY_MESSAGE = "display_message"
ATTR_NOTIFIER_GROUPS = "notifier_groups"
ATTR_REMINDER_SCHEDULE = "reminder_schedule"
ATTR_NEXT_REMINDER = "next_reminder"
ATTR_THROTTLE = "throttle"
ATTR_THROTTLED_SINCE = "throttled_since"
ATTR_DURATION = "duration"
ATTR_EVENT_EXPIRES = "event_expires"
ATTR_TRIGGER_DATA = "trigger_data"
ATTR_TRIGGERS = "triggers"
ATTR_EVENT_TYPE = "event_type"
ATTR_EVENT_DATA = "event_data"
ATTR_ATTRIBUTE = "attribute"
ATTR_VALUE_TEMPLATE = "value_template"
ATTR_MINIMUM = "minimum"
ATTR_MAXIMUM = "maximum"
ATTR_HYSTERESIS = "hysteresis"
ATTR_VALUE = "value"
ATTR_ON_TEMPLATE = "on_template"
ATTR_ON_TRIGGERS = "on_triggers"
ATTR_OFF_TEMPLATE = "off_template"
ATTR_OFF_TRIGGERS = "off_triggers"
ATTR_TARGET_STATES = "target_states"
ATTR_SUPERSEDES = "supersedes"
ATTR_SUPERSEDED_BY = "superseded_by"
ATTR_PRE_ACKED_BY = "pre_acked_by"
ATTR_PRE_SNOOZED_UNTIL = "pre_snoozed_until"
ATTR_BUTTONS = "buttons"
ATTR_BUTTONS_REQUIRE_UNLOCK = "buttons_require_unlock"
ATTR_LABEL = "label"
ATTR_BROKEN_REFERENCES = "broken_references"
ATTR_GENERATED_BY = "generated_by"
# The generator sensor's attributes (spec §12.3).
ATTR_TARGETS = "targets"
ATTR_ALERTS = "alerts"
ATTR_PROBLEMS = "problems"
ATTR_GENERATOR_NAME = "generator_name"
