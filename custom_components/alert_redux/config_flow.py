"""Config flow for the Alert Redux integration."""

from __future__ import annotations

from collections.abc import Mapping
from datetime import timedelta
from enum import StrEnum
from typing import Any

import voluptuous as vol

from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    ConfigSubentryFlow,
    OptionsFlow,
    SubentryFlowResult,
)
from homeassistant.const import CONF_NAME
from homeassistant.core import HomeAssistant, callback
from homeassistant.data_entry_flow import section
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.selector import (
    ActionSelector,
    AreaSelector,
    AreaSelectorConfig,
    BooleanSelector,
    DurationSelector,
    EntitySelector,
    EntitySelectorConfig,
    IconSelector,
    LabelSelector,
    LabelSelectorConfig,
    NumberSelector,
    NumberSelectorConfig,
    NumberSelectorMode,
    ObjectSelector,
    ObjectSelectorConfig,
    SelectOptionDict,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
    TemplateSelector,
    TextSelector,
    TextSelectorConfig,
    TriggerSelector,
)
from homeassistant.helpers.translation import async_get_translations
from homeassistant.util import slugify

from .const import (
    CONDITION_KINDS,
    CONF_ACKNOWLEDGEABLE,
    CONF_LATCHING,
    CONF_AREA_FROM_TARGET,
    CONF_AREA_ID,
    CONF_AREAS,
    CONF_PLACEMENT,
    SECTION_PLACEMENT,
    CONF_DEVICE_CLASSES,
    CONF_DOMAINS,
    CONF_EXCLUDE,
    CONF_GENERATOR,
    CONF_LABELS,
    CONF_NAME_TEMPLATE,
    CONF_PATTERN,
    CONF_TARGETS,
    DATA_GENERATORS,
    CONF_ACTION,
    CONF_ACTIONS,
    CONF_ALERT,
    CONF_ALERT_STATES,
    CONF_ATTRIBUTE,
    CONF_BUTTON_SNOOZE_DURATION,
    CONF_BUTTONS,
    CONF_CLEAR_WHEN_ENDED,
    CONF_CONDITION,
    CONF_DATA,
    CONF_DEFAULT_GROUPS,
    CONF_DEFAULT_REMINDER_SCHEDULE,
    CONF_DEFAULT_THROTTLE,
    CONF_DELAY_OFF,
    CONF_DELAY_ON,
    CONF_DISPLAY_MESSAGE,
    CONF_DONE_MESSAGE,
    CONF_DONE_TITLE,
    CONF_DONE_WINDOW,
    CONF_DURATION,
    CONF_ENDS_BY_ITSELF,
    CONF_ENTITIES,
    CONF_ENTITY_ID,
    CONF_EVENT_DATA,
    CONF_EVENT_DURATIONS,
    CONF_EVENT_TYPE,
    CONF_FALLBACK_GROUP,
    CONF_HYSTERESIS,
    CONF_ICON,
    CONF_KIND,
    CONF_LANGUAGE,
    LANGUAGE_DEFAULT,
    CONF_LOUD,
    CONF_MAXIMUM,
    CONF_MESSAGE,
    CONF_MINIMUM,
    CONF_NOTIFIER_GROUPS,
    CONF_NO_DATA_GRACE,
    CONF_OFF_TEMPLATE,
    CONF_OFF_TRIGGERS,
    CONF_ON_TEMPLATE,
    CONF_ON_TRIGGERS,
    CONF_KEEP_ON_ACK,
    CONF_LABEL,
    CONF_MOBILE,
    CONF_PERSISTENT,
    CONF_PERSISTENT_CLEAR_ON_ACK,
    CONF_PERSISTENT_CLEAR_WHEN_ENDED,
    CONF_PRIORITY,
    CONF_PROXY_SNOOZE_BUTTON,
    CONF_PROXY_SWITCH,
    CONF_PROPAGATION,
    CONF_QUIET_BEHAVIOUR,
    CONF_QUIET_DATA,
    CONF_SHOW_ICON,
    CONF_QUIET_ENTITY,
    CONF_QUIET_THRESHOLD,
    CONF_REMINDER_MESSAGE,
    CONF_REMINDER_SCHEDULE,
    CONF_REMINDER_TITLE,
    CONF_REQUIRE_UNLOCK,
    CONF_RETRY_TIMEOUT,
    CONF_SNOOZE_DURATION,
    CONF_SNOOZE_REMINDER_WINDOW,
    CONF_STARTUP_DELAY,
    CONF_GENERATOR_GRACE,
    CONF_SUBJECT_ENTITY,
    CONF_SUPERSEDES,
    CONF_SUPERSESSION_DEBOUNCE,
    CONF_TARGET,
    CONF_TARGET_STATE,
    CONF_TEMPLATE,
    CONF_THROTTLE,
    CONF_THROTTLE_COUNT,
    CONF_THROTTLE_MINUTES,
    CONF_TITLE,
    CONF_TRIGGERS,
    CONF_USER_DISMISSABLE,
    CONF_USE_DEFAULT_GROUPS,
    CONF_USE_DEFAULT_REMINDERS,
    CONF_USE_DEFAULT_THROTTLE,
    CONF_VALUE_TEMPLATE,
    DOMAIN,
    EVENT_KINDS,
    QUIET_THRESHOLD_DEFAULT,
    SECTION_MESSAGES,
    SECTION_NOTIFICATIONS,
    SECTION_QUIET_HOURS,
    SECTION_SUPERSESSION,
    SECTION_THROTTLING,
    SECTION_VOICE,
    SUBENTRY_ALERT,
    SUBENTRY_GENERATOR,
    SUBENTRY_NOTIFIER_GROUP,
    GENERATOR_KINDS,
    AlertKind,
    AlertState,
    Priority,
    Propagation,
)
from .generators import GeneratorManager
from .model import (
    Settings,
    Throttle,
    format_schedule,
    parse_schedule,
    parse_throttle,
    to_timedelta,
)
from .notifier import MobileFeatures, QuietBehaviour
from .phrases import DATA_PHRASES, PhraseBook, get_phrases, language_name
from .supersession import relationship_targets
from .validation import (
    PLACEHOLDER_TARGET,
    Definitions,
    alert_entity_id,
    async_check_alert,
    async_check_generator,
    check_generator_references,
    check_references,
    generator_node,
    name_in_use,
)

# notify actions that aren't legacy notifiers: offered through the other member kinds.
_NOT_LEGACY_NOTIFIERS = frozenset({"send_message", "persistent_notification"})


class AlertReduxConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle the (single-instance) Alert Redux config flow."""

    VERSION = 1
    MINOR_VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Confirm setup; the defaults are set later, in the options."""
        if user_input is not None:
            return self.async_create_entry(title="Alert Redux", data={})

        return self.async_show_form(step_id="user")

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        """Return the options flow: the global defaults (spec §12.1)."""
        return AlertReduxOptionsFlow()

    @classmethod
    @callback
    def async_get_supported_subentry_types(
        cls, config_entry: ConfigEntry
    ) -> dict[str, type[ConfigSubentryFlow]]:
        """Return the subentry types: alerts, generators, and notifier groups
        (spec §12.1)."""
        return {
            SUBENTRY_ALERT: AlertSubentryFlowHandler,
            SUBENTRY_GENERATOR: GeneratorSubentryFlowHandler,
            SUBENTRY_NOTIFIER_GROUP: NotifierGroupSubentryFlowHandler,
        }


class AlertReduxOptionsFlow(OptionsFlow):
    """Edit the global defaults."""

    async def _async_language_selector(self) -> SelectSelector:
        """Return the choice of language (spec §12.5): Home Assistant's, or one
        with a phrase file, by its own name."""
        book: PhraseBook = self.hass.data[DOMAIN][DATA_PHRASES]

        def _names() -> list[SelectOptionDict]:
            # Babel reads each language's data from disk.
            return [
                SelectOptionDict(value=language, label=language_name(language))
                for language in book.languages
            ]

        options = await self.hass.async_add_executor_job(_names)
        return SelectSelector(
            SelectSelectorConfig(
                options=[
                    SelectOptionDict(value=LANGUAGE_DEFAULT, label=LANGUAGE_DEFAULT),
                    *options,
                ],
                translation_key=CONF_LANGUAGE,
                mode=SelectSelectorMode.DROPDOWN,
            )
        )

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Show and save the defaults."""
        errors: dict[str, str] = {}
        settings = Settings.from_options(self.config_entry.options)
        if user_input is not None:
            try:
                schedule = parse_schedule(
                    user_input.get(CONF_DEFAULT_REMINDER_SCHEDULE, "")
                )
            except ValueError:
                errors["base"] = "invalid_schedule"
            try:
                throttle = parse_throttle(
                    user_input.get(CONF_THROTTLE_COUNT),
                    user_input.get(CONF_THROTTLE_MINUTES),
                )
            except ValueError:
                errors["base"] = "invalid_throttle"
            if not errors:
                # The supersession and quiet-hours sections are flattened into
                # the top level on purpose, as each alert's notifications section
                # is: the sections only group the form, and Settings.from_options
                # reads those keys from the top level. The event durations are
                # stored nested, as the section's own dict; both layouts are
                # established, and changing either would need a migration.
                return self.async_create_entry(
                    data={
                        CONF_NO_DATA_GRACE: user_input[CONF_NO_DATA_GRACE],
                        CONF_STARTUP_DELAY: user_input[CONF_STARTUP_DELAY],
                        CONF_GENERATOR_GRACE: user_input[CONF_GENERATOR_GRACE],
                        CONF_DEFAULT_GROUPS: user_input.get(CONF_DEFAULT_GROUPS, []),
                        CONF_DEFAULT_REMINDER_SCHEDULE: list(schedule),
                        CONF_DEFAULT_THROTTLE: throttle.to_stored() if throttle else [],
                        CONF_FALLBACK_GROUP: user_input.get(CONF_FALLBACK_GROUP),
                        CONF_RETRY_TIMEOUT: user_input[CONF_RETRY_TIMEOUT],
                        CONF_SNOOZE_REMINDER_WINDOW: user_input[
                            CONF_SNOOZE_REMINDER_WINDOW
                        ],
                        CONF_BUTTON_SNOOZE_DURATION: user_input[
                            CONF_BUTTON_SNOOZE_DURATION
                        ],
                        CONF_LANGUAGE: _stored_language(user_input.get(CONF_LANGUAGE)),
                        CONF_EVENT_DURATIONS: user_input.get(CONF_EVENT_DURATIONS)
                        or _event_durations(settings),
                        **(
                            user_input.get(SECTION_SUPERSESSION)
                            or _supersession_options(settings)
                        ),
                        **_quiet_hours_options(
                            user_input.get(SECTION_QUIET_HOURS), settings
                        ),
                    }
                )

        defaults = user_input or {
            CONF_NO_DATA_GRACE: _duration_dict(settings.no_data_grace),
            CONF_STARTUP_DELAY: _duration_dict(settings.startup_delay),
            CONF_GENERATOR_GRACE: _duration_dict(settings.generator_grace),
            CONF_DEFAULT_GROUPS: list(settings.default_groups),
            CONF_DEFAULT_REMINDER_SCHEDULE: format_schedule(settings.reminder_schedule),
            **_throttle_fields(settings.throttle),
            CONF_FALLBACK_GROUP: settings.fallback_group,
            CONF_RETRY_TIMEOUT: _duration_dict(settings.retry_timeout),
            CONF_SNOOZE_REMINDER_WINDOW: _duration_dict(
                settings.snooze_reminder_window
            ),
            CONF_BUTTON_SNOOZE_DURATION: _duration_dict(
                settings.button_snooze_duration
            ),
            CONF_LANGUAGE: settings.language or LANGUAGE_DEFAULT,
        }
        languages = await self._async_language_selector()
        quiet_defaults = defaults.get(SECTION_QUIET_HOURS) or _quiet_hours_options(
            None, settings
        )
        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema(
                {
                    vol.Required(
                        CONF_NO_DATA_GRACE, default=defaults[CONF_NO_DATA_GRACE]
                    ): DurationSelector(),
                    vol.Required(
                        CONF_STARTUP_DELAY, default=defaults[CONF_STARTUP_DELAY]
                    ): DurationSelector(),
                    vol.Required(
                        CONF_GENERATOR_GRACE, default=defaults[CONF_GENERATOR_GRACE]
                    ): DurationSelector(),
                    vol.Optional(
                        CONF_DEFAULT_GROUPS,
                        description=_suggested(defaults, CONF_DEFAULT_GROUPS),
                    ): _groups_selector(self.config_entry),
                    vol.Optional(
                        CONF_DEFAULT_REMINDER_SCHEDULE,
                        description=_suggested(
                            defaults, CONF_DEFAULT_REMINDER_SCHEDULE
                        ),
                    ): TextSelector(),
                    **_throttle_schema(defaults),
                    vol.Optional(
                        CONF_FALLBACK_GROUP,
                        description=_suggested(defaults, CONF_FALLBACK_GROUP),
                    ): _groups_selector(self.config_entry, multiple=False),
                    vol.Required(
                        CONF_RETRY_TIMEOUT, default=defaults[CONF_RETRY_TIMEOUT]
                    ): DurationSelector(),
                    vol.Required(
                        CONF_SNOOZE_REMINDER_WINDOW,
                        default=defaults[CONF_SNOOZE_REMINDER_WINDOW],
                    ): DurationSelector(),
                    vol.Required(
                        CONF_BUTTON_SNOOZE_DURATION,
                        default=defaults[CONF_BUTTON_SNOOZE_DURATION],
                    ): DurationSelector(),
                    vol.Required(
                        CONF_LANGUAGE,
                        default=defaults.get(CONF_LANGUAGE, LANGUAGE_DEFAULT),
                    ): languages,
                    # No default: the frontend then builds the section's value from
                    # its fields' defaults (see the alert form's section).
                    vol.Optional(CONF_EVENT_DURATIONS): section(
                        vol.Schema(
                            {
                                vol.Required(str(priority), default=duration): (
                                    DurationSelector()
                                )
                                for priority, duration in (
                                    defaults.get(CONF_EVENT_DURATIONS)
                                    or _event_durations(settings)
                                ).items()
                            }
                        ),
                        {"collapsed": True},
                    ),
                    vol.Optional(SECTION_QUIET_HOURS): section(
                        vol.Schema(
                            {
                                vol.Optional(
                                    CONF_QUIET_ENTITY,
                                    description=_suggested(
                                        quiet_defaults, CONF_QUIET_ENTITY
                                    ),
                                ): _quiet_entity_selector(),
                                vol.Required(
                                    CONF_QUIET_THRESHOLD,
                                    default=quiet_defaults[CONF_QUIET_THRESHOLD],
                                ): _priority_selector(CONF_PRIORITY),
                            }
                        ),
                        {"collapsed": True},
                    ),
                    vol.Optional(SECTION_SUPERSESSION): section(
                        vol.Schema(
                            {
                                vol.Required(key, default=value): NumberSelector(
                                    NumberSelectorConfig(
                                        min=0,
                                        max=300,
                                        step=0.1,
                                        unit_of_measurement="s",
                                        mode=NumberSelectorMode.BOX,
                                    )
                                )
                                for key, value in (
                                    defaults.get(SECTION_SUPERSESSION)
                                    or _supersession_options(settings)
                                ).items()
                            }
                        ),
                        {"collapsed": True},
                    ),
                }
            ),
            errors=errors,
        )


def _quiet_hours_options(
    section_input: dict[str, Any] | None, settings: Settings
) -> dict[str, Any]:
    """Return the quiet-hours options (spec §9.9) from the form's section, or
    the current settings when the section wasn't sent."""
    if section_input is None:
        return {
            CONF_QUIET_ENTITY: settings.quiet_entity,
            CONF_QUIET_THRESHOLD: settings.quiet_threshold.value,
        }
    return {
        CONF_QUIET_ENTITY: section_input.get(CONF_QUIET_ENTITY) or None,
        CONF_QUIET_THRESHOLD: section_input[CONF_QUIET_THRESHOLD],
    }


def _quiet_entity_selector() -> EntitySelector:
    """Return a selector of the on/off entities that can drive quiet hours."""
    return EntitySelector(
        EntitySelectorConfig(
            domain=["input_boolean", "schedule", "binary_sensor", "switch"]
        )
    )


def _stored_language(value: str | None) -> str | None:
    """Return the chosen language as stored: None for Home Assistant's."""
    return None if not value or value == LANGUAGE_DEFAULT else value


def _priority_selector(
    translation_key: str, extra: tuple[str, ...] = ()
) -> SelectSelector:
    """Return a selector of the priorities, after any extra choices."""
    return SelectSelector(
        SelectSelectorConfig(
            options=[*extra, *(priority.value for priority in Priority)],
            translation_key=translation_key,
            mode=SelectSelectorMode.DROPDOWN,
        )
    )


def _throttle_fields(throttle: Throttle | None) -> dict[str, float]:
    """Return a throttle as the form's two numbers; none leaves them empty."""
    if throttle is None:
        return {}
    return {CONF_THROTTLE_COUNT: throttle.count, CONF_THROTTLE_MINUTES: throttle.minutes}


def _throttle_schema(defaults: dict[str, Any]) -> dict[Any, Any]:
    """Return the throttle's two fields (spec §9.8): both empty for none."""
    return {
        vol.Optional(
            CONF_THROTTLE_COUNT, description=_suggested(defaults, CONF_THROTTLE_COUNT)
        ): NumberSelector(
            NumberSelectorConfig(min=1, step=1, mode=NumberSelectorMode.BOX)
        ),
        vol.Optional(
            CONF_THROTTLE_MINUTES,
            description=_suggested(defaults, CONF_THROTTLE_MINUTES),
        ): NumberSelector(
            NumberSelectorConfig(
                min=0,
                step="any",
                unit_of_measurement="min",
                mode=NumberSelectorMode.BOX,
            )
        ),
    }


def _supersession_options(settings: Settings) -> dict[str, float]:
    """Return the supersession timings in the options' form: seconds."""
    return {
        CONF_SUPERSESSION_DEBOUNCE: settings.supersession_debounce.total_seconds(),
        CONF_DONE_WINDOW: settings.done_window.total_seconds(),
    }


def _event_durations(settings: Settings) -> dict[str, dict[str, int]]:
    """Return the per-priority event durations in the options' form."""
    return {
        priority.value: _duration_dict(duration)
        for priority, duration in settings.event_durations.items()
    }


def _duration_dict(value: timedelta) -> dict[str, int]:
    """Return a timedelta in a duration selector's form."""
    minutes, seconds = divmod(int(value.total_seconds()), 60)
    hours, minutes = divmod(minutes, 60)
    return {"hours": hours, "minutes": minutes, "seconds": seconds}


async def _async_option_labels(hass: HomeAssistant) -> dict[str, str]:
    """Return the selector translations in Home Assistant's language, by key
    under `selector` (`propagation.options.snooze`), English filling any gaps.

    The frontend's dialog for adding or editing one item of a list field doesn't
    translate its selectors' options, so those are labelled here instead.
    """
    prefix = f"component.{DOMAIN}.selector."
    translations = await async_get_translations(
        hass, hass.config.language, "selector", {DOMAIN}
    )
    return {
        key.removeprefix(prefix): text
        for key, text in translations.items()
        if key.startswith(prefix)
    }


def _list_item_select(
    key: str, options: type[StrEnum], labels: Mapping[str, str]
) -> SelectSelector:
    """Return a dropdown for a field of a list item, its options labelled from
    the translations (see _async_option_labels)."""
    return SelectSelector(
        SelectSelectorConfig(
            options=[
                SelectOptionDict(
                    value=option.value,
                    label=labels.get(f"{key}.options.{option.value}", option.value),
                )
                for option in options
            ],
            translation_key=key,
            mode=SelectSelectorMode.DROPDOWN,
        )
    )


def _suggested(defaults: dict[str, Any], key: str) -> dict[str, Any]:
    """Pre-fill an optional field without making its value impossible to clear."""
    if defaults.get(key) in (None, "", []):
        return {}
    return {"suggested_value": defaults[key]}


def _groups_selector(entry: ConfigEntry, multiple: bool = True) -> SelectSelector:
    """Return a selector of the notifier groups."""
    return SelectSelector(
        SelectSelectorConfig(
            options=[
                SelectOptionDict(value=subentry_id, label=subentry.title)
                for subentry_id, subentry in entry.subentries.items()
                if subentry.subentry_type == SUBENTRY_NOTIFIER_GROUP
            ],
            multiple=multiple,
            mode=SelectSelectorMode.DROPDOWN,
        )
    )


def _flatten(user_input: dict[str, Any]) -> dict[str, Any]:
    """Return a submitted form with its sections' fields brought to the top level."""
    flat = dict(user_input)
    for name in (
        SECTION_NOTIFICATIONS,
        SECTION_THROTTLING,
        SECTION_MESSAGES,
        SECTION_SUPERSESSION,
        SECTION_VOICE,
        SECTION_PLACEMENT,
    ):
        flat |= flat.pop(name, None) or {}
    return flat


def _alerts_selector(exclude: str | None) -> EntitySelector:
    """Return a selector of the other alerts."""
    return EntitySelector(
        EntitySelectorConfig(
            domain=DOMAIN, exclude_entities=[exclude] if exclude else []
        )
    )


def _supersession_section(
    defaults: dict[str, Any],
    own: str | None,
    labels: Mapping[str, str],
    generators: list[SelectOptionDict] | None = None,
) -> section:
    """Return the alert form's supersession section (spec §8).

    A generator's (spec §12.3) also offers the other generators, given as
    generators: each of its alerts then supersedes that generator's alert for
    the same target.
    """
    targets: dict[str, Any] = {
        CONF_ALERT: {
            "required": generators is None,
            "selector": _alerts_selector(own),
        }
    }
    if generators is not None:
        targets = {
            CONF_GENERATOR: {
                "selector": SelectSelector(
                    SelectSelectorConfig(
                        options=generators, mode=SelectSelectorMode.DROPDOWN
                    )
                ),
            },
            CONF_ALERT: targets[CONF_ALERT],
        }
    return section(
        vol.Schema(
            {
                vol.Optional(
                    CONF_SUPERSEDES, description=_suggested(defaults, CONF_SUPERSEDES)
                ): ObjectSelector(
                    ObjectSelectorConfig(
                        multiple=True,
                        label_field=(
                            CONF_ALERT if generators is None else CONF_GENERATOR
                        ),
                        translation_key=(
                            CONF_SUPERSEDES
                            if generators is None
                            else f"{CONF_GENERATOR}_{CONF_SUPERSEDES}"
                        ),
                        fields={
                            **targets,
                            CONF_PROPAGATION: {
                                "selector": _list_item_select(
                                    CONF_PROPAGATION, Propagation, labels
                                ),
                            },
                            CONF_SNOOZE_DURATION: {"selector": DurationSelector()},
                        },
                    )
                ),
            }
        ),
        {"collapsed": True},
    )


def _notifications_section(entry: ConfigEntry, defaults: dict[str, Any]) -> section:
    """Return the alert form's notifications and reminders section: groups,
    reminders, and buttons (spec §9.4, §9.6, §9.11).

    Each "use the default" checkbox stands for the setting being absent from the
    alert's data; with it off, the field is the alert's own, and may be empty.
    """
    schema: dict[Any, Any] = {
        vol.Required(
            CONF_USE_DEFAULT_GROUPS,
            default=defaults.get(CONF_USE_DEFAULT_GROUPS, True),
        ): BooleanSelector(),
        vol.Optional(
            CONF_NOTIFIER_GROUPS, description=_suggested(defaults, CONF_NOTIFIER_GROUPS)
        ): _groups_selector(entry),
        vol.Required(
            CONF_USE_DEFAULT_REMINDERS,
            default=defaults.get(CONF_USE_DEFAULT_REMINDERS, True),
        ): BooleanSelector(),
        vol.Optional(
            CONF_REMINDER_SCHEDULE,
            description=_suggested(defaults, CONF_REMINDER_SCHEDULE),
        ): TextSelector(),
    }
    # Notification buttons (spec §9.11).
    schema[
        vol.Optional(CONF_BUTTONS, description=_suggested(defaults, CONF_BUTTONS))
    ] = ObjectSelector(
        ObjectSelectorConfig(
            multiple=True,
            label_field=CONF_LABEL,
            translation_key=CONF_BUTTONS,
            fields={
                CONF_LABEL: {"required": True, "selector": TextSelector()},
                CONF_ACTION: {"required": True, "selector": ActionSelector()},
                CONF_REQUIRE_UNLOCK: {"selector": BooleanSelector()},
            },
        )
    )
    schema[
        vol.Optional(
            CONF_BUTTON_SNOOZE_DURATION,
            description=_suggested(defaults, CONF_BUTTON_SNOOZE_DURATION),
        )
    ] = DurationSelector()
    return section(vol.Schema(schema), {"collapsed": True})


def _throttling_section(defaults: dict[str, Any]) -> section:
    """Return the alert form's throttling section (spec §9.8)."""
    schema: dict[Any, Any] = {
        vol.Required(
            CONF_USE_DEFAULT_THROTTLE,
            default=defaults.get(CONF_USE_DEFAULT_THROTTLE, True),
        ): BooleanSelector(),
        **_throttle_schema(defaults),
    }
    return section(vol.Schema(schema), {"collapsed": True})


def _messages_section(defaults: dict[str, Any]) -> section:
    """Return the alert form's messages section: the notifications' titles and
    messages, and the card's message (spec §9.5)."""
    keys = (
        CONF_TITLE,
        CONF_MESSAGE,
        CONF_DISPLAY_MESSAGE,
        CONF_REMINDER_TITLE,
        CONF_REMINDER_MESSAGE,
        CONF_DONE_TITLE,
        CONF_DONE_MESSAGE,
    )
    schema: dict[Any, Any] = {
        vol.Optional(key, description=_suggested(defaults, key)): TemplateSelector()
        for key in keys
    }
    return section(vol.Schema(schema), {"collapsed": True})


def _alert_form_defaults(data: dict[str, Any]) -> dict[str, Any]:
    """Return an alert's stored data in its form's shape, to pre-fill an edit."""
    defaults = dict(data)
    defaults[CONF_USE_DEFAULT_GROUPS] = CONF_NOTIFIER_GROUPS not in data
    defaults[CONF_USE_DEFAULT_REMINDERS] = CONF_REMINDER_SCHEDULE not in data
    if CONF_REMINDER_SCHEDULE in data:
        defaults[CONF_REMINDER_SCHEDULE] = format_schedule(data[CONF_REMINDER_SCHEDULE])
    defaults[CONF_USE_DEFAULT_THROTTLE] = CONF_THROTTLE not in data
    defaults.update(_throttle_fields(Throttle.from_stored(data.get(CONF_THROTTLE))))
    return defaults


def _alert_schema(
    kind: AlertKind,
    defaults: dict[str, Any],
    entry: ConfigEntry,
    labels: Mapping[str, str],
    own: str | None = None,
    *,
    generator: bool = False,
    own_generator: str | None = None,
) -> vol.Schema:
    """Return the form for an alert of the given kind, pre-filled from defaults.

    labels are the option labels of list fields (_async_option_labels). own is
    the alert's own entity ID, when editing, so that it can't pick itself;
    own_generator is a generator's own subentry ID. A generator's form (spec §12.3) has a name template and the target criteria
    instead of the kind's entity and the subject entity, which are the target.
    """
    schema: dict[Any, Any] = {
        vol.Required(CONF_NAME, default=defaults.get(CONF_NAME, vol.UNDEFINED)): (
            TextSelector()
        ),
    }
    if generator:
        schema[
            vol.Optional(
                CONF_NAME_TEMPLATE, description=_suggested(defaults, CONF_NAME_TEMPLATE)
            )
        ] = TemplateSelector()
        schema[vol.Required(CONF_TARGETS)] = _targets_section(
            defaults.get(CONF_TARGETS) or {}
        )
    schema |= {
        vol.Required(
            CONF_PRIORITY, default=defaults.get(CONF_PRIORITY, Priority.WARNING)
        ): SelectSelector(
            SelectSelectorConfig(
                options=[priority.value for priority in Priority],
                translation_key=CONF_PRIORITY,
                mode=SelectSelectorMode.DROPDOWN,
            )
        ),
        vol.Optional(CONF_ICON, description=_suggested(defaults, CONF_ICON)): (
            IconSelector()
        ),
        # With the name, priority, and icon, since that's when you think of where an
        # alert is. The other sections follow the fields, in alphabetical order.
        vol.Required(SECTION_PLACEMENT): _placement_section(defaults, generator),
    }
    if kind is AlertKind.STATE:
        if not generator:
            schema[
                vol.Required(
                    CONF_ENTITY_ID, default=defaults.get(CONF_ENTITY_ID, vol.UNDEFINED)
                )
            ] = EntitySelector()
        schema[
            vol.Required(
                CONF_TARGET_STATE,
                default=defaults.get(CONF_TARGET_STATE, vol.UNDEFINED),
            )
        ] = TextSelector()
    elif kind is AlertKind.TEMPLATE:
        schema[
            vol.Required(
                CONF_TEMPLATE, default=defaults.get(CONF_TEMPLATE, vol.UNDEFINED)
            )
        ] = TemplateSelector()
    elif kind is AlertKind.ALERT_STATE:
        if not generator:
            schema[
                vol.Required(
                    CONF_ALERT, default=defaults.get(CONF_ALERT, vol.UNDEFINED)
                )
            ] = _alerts_selector(own)
        schema[
            vol.Required(
                CONF_ALERT_STATES,
                default=defaults.get(CONF_ALERT_STATES, [AlertState.ACTIVE.value]),
            )
        ] = SelectSelector(
            SelectSelectorConfig(
                options=[state.value for state in AlertState],
                multiple=True,
                translation_key=CONF_ALERT_STATES,
                mode=SelectSelectorMode.LIST,
            )
        )
    elif kind is AlertKind.THRESHOLD:
        for key, selector in (
            *(() if generator else ((CONF_ENTITY_ID, EntitySelector()),)),
            (CONF_ATTRIBUTE, TextSelector()),
            (CONF_VALUE_TEMPLATE, TemplateSelector()),
            (CONF_MINIMUM, TemplateSelector()),
            (CONF_MAXIMUM, TemplateSelector()),
        ):
            schema[vol.Optional(key, description=_suggested(defaults, key))] = selector
        schema[
            vol.Required(CONF_HYSTERESIS, default=defaults.get(CONF_HYSTERESIS, 0))
        ] = NumberSelector(
            NumberSelectorConfig(min=0, step="any", mode=NumberSelectorMode.BOX)
        )
    elif kind is AlertKind.ON_OFF:
        for key, selector in (
            (CONF_ON_TEMPLATE, TemplateSelector()),
            (CONF_ON_TRIGGERS, TriggerSelector()),
            (CONF_OFF_TEMPLATE, TemplateSelector()),
            (CONF_OFF_TRIGGERS, TriggerSelector()),
        ):
            schema[vol.Optional(key, description=_suggested(defaults, key))] = selector
    elif kind is AlertKind.TRIGGER:
        schema[
            vol.Required(
                CONF_TRIGGERS, default=defaults.get(CONF_TRIGGERS, vol.UNDEFINED)
            )
        ] = TriggerSelector()
    elif kind is AlertKind.EVENT:
        schema[
            vol.Required(
                CONF_EVENT_TYPE, default=defaults.get(CONF_EVENT_TYPE, vol.UNDEFINED)
            )
        ] = TextSelector()
        schema[
            vol.Optional(
                CONF_EVENT_DATA, description=_suggested(defaults, CONF_EVENT_DATA)
            )
        ] = ObjectSelector()
    if kind in EVENT_KINDS:
        for key, selector in (
            (CONF_CONDITION, TemplateSelector()),
            (CONF_DURATION, DurationSelector()),
        ):
            schema[vol.Optional(key, description=_suggested(defaults, key))] = selector
    if kind in CONDITION_KINDS:
        for key, selector in (
            (CONF_CONDITION, TemplateSelector()),
            (CONF_DELAY_ON, DurationSelector()),
            (CONF_DELAY_OFF, DurationSelector()),
        ):
            schema[vol.Optional(key, description=_suggested(defaults, key))] = selector
    schema[
        vol.Required(
            CONF_ACKNOWLEDGEABLE, default=defaults.get(CONF_ACKNOWLEDGEABLE, True)
        )
    ] = BooleanSelector()
    schema[
        vol.Required(CONF_LATCHING, default=defaults.get(CONF_LATCHING, False))
    ] = BooleanSelector()
    if kind is AlertKind.MANUAL:
        schema[
            vol.Required(
                CONF_USER_DISMISSABLE,
                default=defaults.get(CONF_USER_DISMISSABLE, False),
            )
        ] = BooleanSelector()
        schema[
            vol.Required(
                CONF_ENDS_BY_ITSELF,
                default=defaults.get(CONF_ENDS_BY_ITSELF, False),
            )
        ] = BooleanSelector()
        schema[
            vol.Optional(CONF_DURATION, description=_suggested(defaults, CONF_DURATION))
        ] = DurationSelector()
    if not generator:
        schema[
            vol.Optional(
                CONF_SUBJECT_ENTITY,
                description=_suggested(defaults, CONF_SUBJECT_ENTITY),
            )
        ] = EntitySelector()
    if kind in CONDITION_KINDS:
        schema[
            vol.Optional(
                CONF_NO_DATA_GRACE, description=_suggested(defaults, CONF_NO_DATA_GRACE)
            )
        ] = DurationSelector()
    # Required, and without a default: the frontend then builds the section's
    # value from its fields' defaults and suggested values. With a default of {},
    # it used that instead, so the section showed empty and saving wiped it.
    schema[vol.Required(SECTION_NOTIFICATIONS)] = _notifications_section(
        entry, defaults
    )
    schema[vol.Required(SECTION_THROTTLING)] = _throttling_section(defaults)
    schema[vol.Required(SECTION_MESSAGES)] = _messages_section(defaults)
    schema[vol.Required(SECTION_SUPERSESSION)] = _supersession_section(
        defaults,
        own,
        labels,
        _other_generators(entry, own_generator) if generator else None,
    )
    schema[vol.Required(SECTION_VOICE)] = _voice_section(defaults)
    return vol.Schema(schema)


def _placement_section(defaults: dict[str, Any], generator: bool) -> section:
    """Return the area and labels section (spec §11.6).

    An alert's are the entity registry's: editing one pre-fills them from there,
    and saving writes them back. A generator's are given to all its alerts: a
    fixed area, or the target's own, and labels.
    """
    schema: dict[Any, Any] = {}
    if generator:
        schema[
            vol.Required(
                CONF_AREA_FROM_TARGET, default=defaults.get(CONF_AREA_FROM_TARGET, True)
            )
        ] = BooleanSelector()
    schema[
        vol.Optional(CONF_AREA_ID, description=_suggested(defaults, CONF_AREA_ID))
    ] = AreaSelector()
    schema[
        vol.Optional(CONF_LABELS, description=_suggested(defaults, CONF_LABELS))
    ] = LabelSelector(LabelSelectorConfig(multiple=True))
    return section(vol.Schema(schema), {"collapsed": True})


def _placement_data(user_input: dict[str, Any]) -> dict[str, Any]:
    """Return an alert form's area and labels, without what is empty."""
    placement: dict[str, Any] = {}
    if area := user_input.get(CONF_AREA_ID):
        placement[CONF_AREA_ID] = area
    if labels := user_input.get(CONF_LABELS):
        placement[CONF_LABELS] = list(labels)
    return placement


def _generator_placement(user_input: dict[str, Any]) -> dict[str, Any]:
    """Return a generator form's placement: the target's area or a fixed one, and
    labels. Nothing set stores nothing."""
    placement: dict[str, Any] = {}
    if user_input.get(CONF_AREA_FROM_TARGET):
        placement[CONF_AREA_FROM_TARGET] = True
    elif area := user_input.get(CONF_AREA_ID):
        placement[CONF_AREA_ID] = area
    if labels := user_input.get(CONF_LABELS):
        placement[CONF_LABELS] = list(labels)
    return placement


def _registry_placement(hass: HomeAssistant, entity_id: str | None) -> dict[str, Any]:
    """Return an alert's area and labels as the form shows them."""
    entry = er.async_get(hass).async_get(entity_id) if entity_id else None
    if entry is None:
        return {}
    return {CONF_AREA_ID: entry.area_id, CONF_LABELS: sorted(entry.labels)}


def _write_registry_placement(
    hass: HomeAssistant, entity_id: str | None, placement: dict[str, Any]
) -> None:
    """Write an alert's area and labels from its form to the entity registry."""
    registry = er.async_get(hass)
    if entity_id is not None and registry.async_get(entity_id) is not None:
        registry.async_update_entity(
            entity_id,
            area_id=placement.get(CONF_AREA_ID),
            labels=set(placement.get(CONF_LABELS, ())),
        )


def _generator_placement_defaults(data: dict[str, Any]) -> dict[str, Any]:
    """Return a generator's stored placement as its form shows it. A generator
    that has none is one that predates it: its alerts' areas aren't touched."""
    stored = data.get(CONF_PLACEMENT) or {}
    return {
        CONF_AREA_FROM_TARGET: bool(stored.get(CONF_AREA_FROM_TARGET)),
        CONF_AREA_ID: stored.get(CONF_AREA_ID),
        CONF_LABELS: stored.get(CONF_LABELS),
    }


def _voice_section(defaults: dict[str, Any]) -> section:
    """Return the voice assistants section: the proxies (spec §14.2)."""
    return section(
        vol.Schema(
            {
                vol.Required(
                    key, default=defaults.get(key, False)
                ): BooleanSelector()
                for key in (CONF_PROXY_SWITCH, CONF_PROXY_SNOOZE_BUTTON)
            }
        ),
        {"collapsed": True},
    )


def _other_generators(entry: ConfigEntry, own: str | None) -> list[SelectOptionDict]:
    """Return the generators a generator's alerts can supersede: the others."""
    return [
        SelectOptionDict(value=subentry_id, label=subentry.title)
        for subentry_id, subentry in entry.subentries.items()
        if subentry.subentry_type == SUBENTRY_GENERATOR and subentry_id != own
    ]


def _targets_section(defaults: dict[str, Any]) -> section:
    """Return a generator's target criteria (spec §12.3): AND across the
    criteria, OR within each."""
    text_list = TextSelector(TextSelectorConfig(multiple=True))
    schema: dict[Any, Any] = {}
    for key, selector in (
        (CONF_LABELS, LabelSelector(LabelSelectorConfig(multiple=True))),
        (CONF_AREAS, AreaSelector(AreaSelectorConfig(multiple=True))),
        (CONF_DOMAINS, text_list),
        (CONF_DEVICE_CLASSES, text_list),
        (CONF_PATTERN, TextSelector()),
        (CONF_EXCLUDE, EntitySelector(EntitySelectorConfig(multiple=True))),
    ):
        schema[vol.Optional(key, description=_suggested(defaults, key))] = selector
    return section(vol.Schema(schema), {"collapsed": False})


class AlertSubentryFlowHandler(ConfigSubentryFlow):
    """Create and edit alerts: a menu of kinds, then each kind's form."""

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> SubentryFlowResult:
        """Choose the kind of alert to create."""
        return self.async_show_menu(
            step_id="user", menu_options=[kind.value for kind in AlertKind]
        )

    async def async_step_manual(
        self, user_input: dict[str, Any] | None = None
    ) -> SubentryFlowResult:
        """Create a manual alert."""
        return await self._async_step_alert(AlertKind.MANUAL, user_input)

    async def async_step_state(
        self, user_input: dict[str, Any] | None = None
    ) -> SubentryFlowResult:
        """Create a state alert."""
        return await self._async_step_alert(AlertKind.STATE, user_input)

    async def async_step_template(
        self, user_input: dict[str, Any] | None = None
    ) -> SubentryFlowResult:
        """Create a template alert."""
        return await self._async_step_alert(AlertKind.TEMPLATE, user_input)

    async def async_step_on_off(
        self, user_input: dict[str, Any] | None = None
    ) -> SubentryFlowResult:
        """Create an on/off alert."""
        return await self._async_step_alert(AlertKind.ON_OFF, user_input)

    async def async_step_threshold(
        self, user_input: dict[str, Any] | None = None
    ) -> SubentryFlowResult:
        """Create a threshold alert."""
        return await self._async_step_alert(AlertKind.THRESHOLD, user_input)

    async def async_step_trigger(
        self, user_input: dict[str, Any] | None = None
    ) -> SubentryFlowResult:
        """Create a trigger alert."""
        return await self._async_step_alert(AlertKind.TRIGGER, user_input)

    async def async_step_event(
        self, user_input: dict[str, Any] | None = None
    ) -> SubentryFlowResult:
        """Create a bus event alert."""
        return await self._async_step_alert(AlertKind.EVENT, user_input)

    async def async_step_alert_state(
        self, user_input: dict[str, Any] | None = None
    ) -> SubentryFlowResult:
        """Create an alert state alert."""
        return await self._async_step_alert(AlertKind.ALERT_STATE, user_input)

    async def async_step_reconfigure(
        self, user_input: dict[str, Any] | None = None
    ) -> SubentryFlowResult:
        """Edit an alert with its kind's form; the kind can't be changed."""
        kind = AlertKind(self._get_reconfigure_subentry().data[CONF_KIND])
        return await self._async_step_alert(kind, user_input, reconfigure=True)

    async def async_step_reconfigure_manual(
        self, user_input: dict[str, Any] | None = None
    ) -> SubentryFlowResult:
        """Edit a manual alert."""
        return await self._async_step_alert(AlertKind.MANUAL, user_input, True)

    async def async_step_reconfigure_state(
        self, user_input: dict[str, Any] | None = None
    ) -> SubentryFlowResult:
        """Edit a state alert."""
        return await self._async_step_alert(AlertKind.STATE, user_input, True)

    async def async_step_reconfigure_template(
        self, user_input: dict[str, Any] | None = None
    ) -> SubentryFlowResult:
        """Edit a template alert."""
        return await self._async_step_alert(AlertKind.TEMPLATE, user_input, True)

    async def async_step_reconfigure_on_off(
        self, user_input: dict[str, Any] | None = None
    ) -> SubentryFlowResult:
        """Edit an on/off alert."""
        return await self._async_step_alert(AlertKind.ON_OFF, user_input, True)

    async def async_step_reconfigure_threshold(
        self, user_input: dict[str, Any] | None = None
    ) -> SubentryFlowResult:
        """Edit a threshold alert."""
        return await self._async_step_alert(AlertKind.THRESHOLD, user_input, True)

    async def async_step_reconfigure_trigger(
        self, user_input: dict[str, Any] | None = None
    ) -> SubentryFlowResult:
        """Edit a trigger alert."""
        return await self._async_step_alert(AlertKind.TRIGGER, user_input, True)

    async def async_step_reconfigure_event(
        self, user_input: dict[str, Any] | None = None
    ) -> SubentryFlowResult:
        """Edit a bus event alert."""
        return await self._async_step_alert(AlertKind.EVENT, user_input, True)

    async def async_step_reconfigure_alert_state(
        self, user_input: dict[str, Any] | None = None
    ) -> SubentryFlowResult:
        """Edit an alert state alert."""
        return await self._async_step_alert(AlertKind.ALERT_STATE, user_input, True)

    async def _async_step_alert(
        self,
        kind: AlertKind,
        user_input: dict[str, Any] | None,
        reconfigure: bool = False,
    ) -> SubentryFlowResult:
        """Show a kind's form, and create or update the alert from it."""
        subentry = self._get_reconfigure_subentry() if reconfigure else None
        own = (
            alert_entity_id(self.hass, subentry.subentry_id) if subentry else None
        )
        errors: dict[str, str] = {}
        if user_input is not None:
            user_input = _flatten(user_input)
            name = user_input[CONF_NAME].strip()
            if name_in_use(
                self._get_entry(),
                SUBENTRY_ALERT,
                name,
                subentry.subentry_id if subentry else None,
            ):
                errors[CONF_NAME] = "name_exists"
            try:
                data = {CONF_KIND: kind, **_alert_data(kind, user_input)}
            except _InvalidThrottle:
                errors["base"] = "invalid_throttle"
            except ValueError:
                errors["base"] = "invalid_schedule"
            else:
                if error := await async_check_alert(
                    self.hass, kind, data
                ) or check_references(
                    Definitions.from_entry(self.hass, self._get_entry()),
                    own or f"{DOMAIN}.{slugify(name)}",
                    subentry.subentry_id if subentry else None,
                    data,
                ):
                    errors["base"] = error
            if not errors:
                placement = _placement_data(user_input)
                if subentry is None:
                    # The alert has no entity yet: the values travel with it, and
                    # are applied once, when it's added (spec §11.6).
                    if placement:
                        data[CONF_PLACEMENT] = placement
                    return self.async_create_entry(title=name, data=data)
                _write_registry_placement(self.hass, own, placement)
                return self.async_update_and_abort(
                    self._get_entry(), subentry, title=name, data=data
                )

        if user_input is not None:
            defaults = user_input
        elif subentry is not None:
            defaults = {
                CONF_NAME: subentry.title,
                **_alert_form_defaults(subentry.data),
                **_registry_placement(self.hass, own),
            }
        else:
            defaults = {}
        return self.async_show_form(
            step_id=f"reconfigure_{kind}" if reconfigure else kind.value,
            data_schema=_alert_schema(
                kind,
                defaults,
                self._get_entry(),
                await _async_option_labels(self.hass),
                own,
            ),
            errors=errors,
            description_placeholders=(
                {
                    "referrers": _referrers(
                        self.hass, self._get_entry(), subentry.subentry_id
                    )
                }
                if subentry
                else None
            ),
        )


def _alert_data(kind: AlertKind, user_input: dict[str, Any]) -> dict[str, Any]:
    """Return the subentry data from a submitted form (the name is the title)."""
    data = {
        CONF_PRIORITY: user_input[CONF_PRIORITY],
        CONF_ACKNOWLEDGEABLE: user_input[CONF_ACKNOWLEDGEABLE],
    }
    # Stored only when set, so alerts made before it existed stay as they were.
    if user_input.get(CONF_LATCHING):
        data[CONF_LATCHING] = True
    if kind is AlertKind.MANUAL:
        data[CONF_USER_DISMISSABLE] = user_input[CONF_USER_DISMISSABLE]
        data[CONF_ENDS_BY_ITSELF] = user_input[CONF_ENDS_BY_ITSELF]
    elif kind is AlertKind.STATE:
        data[CONF_ENTITY_ID] = user_input[CONF_ENTITY_ID]
        data[CONF_TARGET_STATE] = user_input[CONF_TARGET_STATE].strip()
    elif kind is AlertKind.TEMPLATE:
        data[CONF_TEMPLATE] = user_input[CONF_TEMPLATE]
    elif kind is AlertKind.ALERT_STATE:
        data[CONF_ALERT] = user_input[CONF_ALERT]
        data[CONF_ALERT_STATES] = list(user_input.get(CONF_ALERT_STATES) or [])
    elif kind is AlertKind.THRESHOLD:
        data[CONF_HYSTERESIS] = user_input.get(CONF_HYSTERESIS) or 0
    elif kind is AlertKind.TRIGGER:
        data[CONF_TRIGGERS] = user_input[CONF_TRIGGERS]
    elif kind is AlertKind.EVENT:
        data[CONF_EVENT_TYPE] = user_input[CONF_EVENT_TYPE].strip()
    optional = [
        CONF_ICON,
        CONF_SUBJECT_ENTITY,
        CONF_TITLE,
        CONF_MESSAGE,
        CONF_DISPLAY_MESSAGE,
        CONF_REMINDER_TITLE,
        CONF_REMINDER_MESSAGE,
        CONF_DONE_TITLE,
        CONF_DONE_MESSAGE,
    ]
    if kind in CONDITION_KINDS:
        optional += [CONF_CONDITION, CONF_DELAY_ON, CONF_DELAY_OFF, CONF_NO_DATA_GRACE]
        if kind is AlertKind.THRESHOLD:
            optional += [
                CONF_ENTITY_ID,
                CONF_ATTRIBUTE,
                CONF_VALUE_TEMPLATE,
                CONF_MINIMUM,
                CONF_MAXIMUM,
            ]
        elif kind is AlertKind.ON_OFF:
            optional += [
                CONF_ON_TEMPLATE,
                CONF_ON_TRIGGERS,
                CONF_OFF_TEMPLATE,
                CONF_OFF_TRIGGERS,
            ]
    elif kind in EVENT_KINDS:
        optional += [CONF_CONDITION, CONF_DURATION]
        if kind is AlertKind.EVENT:
            optional.append(CONF_EVENT_DATA)
    elif kind is AlertKind.MANUAL:
        optional.append(CONF_DURATION)
    for key in optional:
        value = user_input.get(key)
        if isinstance(value, str):
            value = value.strip()
        if value not in (None, "", {}, []):
            data[key] = value
    if supersedes := [
        _relationship(rel)
        for rel in user_input.get(CONF_SUPERSEDES) or []
        if isinstance(rel, dict) and rel.get(CONF_ALERT)
    ]:
        data[CONF_SUPERSEDES] = supersedes
    if buttons := [_button(item) for item in user_input.get(CONF_BUTTONS) or []]:
        data[CONF_BUTTONS] = buttons
    # The voice proxies, stored only when wanted (spec §14.2).
    for key in (CONF_PROXY_SWITCH, CONF_PROXY_SNOOZE_BUTTON):
        if user_input.get(key):
            data[key] = True
    # A zero duration means the default.
    if to_timedelta(user_input.get(CONF_BUTTON_SNOOZE_DURATION)):
        data[CONF_BUTTON_SNOOZE_DURATION] = user_input[CONF_BUTTON_SNOOZE_DURATION]
    if not user_input.get(CONF_USE_DEFAULT_GROUPS, True):
        data[CONF_NOTIFIER_GROUPS] = list(user_input.get(CONF_NOTIFIER_GROUPS, []))
    if not user_input.get(CONF_USE_DEFAULT_REMINDERS, True):
        # Raises ValueError for a schedule that won't parse.
        data[CONF_REMINDER_SCHEDULE] = list(
            parse_schedule(user_input.get(CONF_REMINDER_SCHEDULE, ""))
        )
    if not user_input.get(CONF_USE_DEFAULT_THROTTLE, True):
        try:
            throttle = parse_throttle(
                user_input.get(CONF_THROTTLE_COUNT),
                user_input.get(CONF_THROTTLE_MINUTES),
            )
        except ValueError as err:
            raise _InvalidThrottle from err
        # Empty means the alert isn't throttled, whatever the default.
        data[CONF_THROTTLE] = throttle.to_stored() if throttle else []
    return data


class _InvalidThrottle(ValueError):
    """The form's throttle doesn't make sense."""


def _button(item: Any) -> dict[str, Any]:
    """Return a notification button from the form, in its stored form."""
    item = item if isinstance(item, dict) else {}
    button: dict[str, Any] = {
        CONF_LABEL: str(item.get(CONF_LABEL) or "").strip(),
        CONF_ACTION: item.get(CONF_ACTION),
    }
    if item.get(CONF_REQUIRE_UNLOCK):
        button[CONF_REQUIRE_UNLOCK] = True
    return button


def _relationship(rel: dict[str, Any]) -> dict[str, Any]:
    """Return a submitted relationship as stored: no propagation means none.

    A snooze duration is kept only for the snooze propagation.
    """
    relationship: dict[str, Any] = {CONF_ALERT: rel[CONF_ALERT]}
    propagation = rel.get(CONF_PROPAGATION) or Propagation.NONE
    if propagation != Propagation.NONE:
        relationship[CONF_PROPAGATION] = propagation
    if propagation == Propagation.SNOOZE and rel.get(CONF_SNOOZE_DURATION):
        relationship[CONF_SNOOZE_DURATION] = rel[CONF_SNOOZE_DURATION]
    return relationship


def _referrers(hass: HomeAssistant, entry: ConfigEntry, subentry_id: str) -> str:
    """Return the names of the alerts that refer to an alert, for its edit form.

    Deleting an alert that others refer to is allowed, but leaves their
    references dangling (spec §12.4), so the edit form lists them.
    """
    own = alert_entity_id(hass, subentry_id)
    names = sorted(
        other.title
        for other_id, other in entry.subentries.items()
        if other.subentry_type in (SUBENTRY_ALERT, SUBENTRY_GENERATOR)
        and other_id != subentry_id
        and own is not None
        and (
            other.data.get(CONF_ALERT) == own
            or own in relationship_targets(other.data.get(CONF_SUPERSEDES, []))
        )
    )
    return _referrers_text(hass, names, "forms.alert_referrers")


def _referrers_text(hass: HomeAssistant, names: list[str], key: str) -> str:
    """Return an edit form's referrers: "none.", or their names and a warning.

    Translations can't be conditional, so the warning about deleting, which
    only makes sense when there are referrers, comes with their names, in Alert
    Redux's language (spec §12.5).
    """
    phrases = get_phrases(hass)
    if not names:
        return phrases.text("forms.no_referrers")
    return phrases.text(key, names=phrases.and_list(names))


def _legacy_notifiers(hass: HomeAssistant) -> list[str]:
    """Return the legacy notify actions currently registered."""
    return sorted(
        f"notify.{service}"
        for service in hass.services.async_services_for_domain("notify")
        if service not in _NOT_LEGACY_NOTIFIERS
    )


def _group_schema(
    hass: HomeAssistant, defaults: dict[str, Any], labels: Mapping[str, str]
) -> vol.Schema:
    """Return the notifier group form, pre-filled from defaults (spec §9.3)."""
    return vol.Schema(
        {
            vol.Required(CONF_NAME, default=defaults.get(CONF_NAME, vol.UNDEFINED)): (
                TextSelector()
            ),
            vol.Required(CONF_LOUD, default=defaults.get(CONF_LOUD, False)): (
                BooleanSelector()
            ),
            # Quiet hours (spec §9.9); only for loud groups.
            vol.Optional(
                CONF_QUIET_ENTITY, description=_suggested(defaults, CONF_QUIET_ENTITY)
            ): _quiet_entity_selector(),
            vol.Required(
                CONF_QUIET_THRESHOLD,
                default=defaults.get(CONF_QUIET_THRESHOLD, QUIET_THRESHOLD_DEFAULT),
            ): _priority_selector(CONF_QUIET_THRESHOLD, (QUIET_THRESHOLD_DEFAULT,)),
            vol.Required(
                CONF_QUIET_BEHAVIOUR,
                default=defaults.get(CONF_QUIET_BEHAVIOUR, QuietBehaviour.HOLD),
            ): SelectSelector(
                SelectSelectorConfig(
                    options=[behaviour.value for behaviour in QuietBehaviour],
                    translation_key=CONF_QUIET_BEHAVIOUR,
                    mode=SelectSelectorMode.LIST,
                )
            ),
            vol.Optional(
                CONF_ENTITIES, description=_suggested(defaults, CONF_ENTITIES)
            ): EntitySelector(EntitySelectorConfig(domain="notify", multiple=True)),
            vol.Optional(
                CONF_ACTIONS, description=_suggested(defaults, CONF_ACTIONS)
            ): ObjectSelector(
                ObjectSelectorConfig(
                    multiple=True,
                    label_field=CONF_ACTION,
                    translation_key=CONF_ACTIONS,
                    fields={
                        CONF_ACTION: {
                            "required": True,
                            "selector": SelectSelector(
                                SelectSelectorConfig(
                                    options=_legacy_notifiers(hass),
                                    custom_value=True,
                                    mode=SelectSelectorMode.DROPDOWN,
                                )
                            ),
                        },
                        CONF_DATA: {"selector": ObjectSelector()},
                        CONF_TARGET: {"selector": TextSelector()},
                        # Unset means the defaults: the form can't set defaults
                        # inside a list, so each field reads "off" as the default.
                        CONF_MOBILE: {
                            "selector": _list_item_select(
                                CONF_MOBILE, MobileFeatures, labels
                            ),
                        },
                        CONF_KEEP_ON_ACK: {"selector": BooleanSelector()},
                        CONF_CLEAR_WHEN_ENDED: {"selector": BooleanSelector()},
                        CONF_QUIET_DATA: {"selector": ObjectSelector()},
                        CONF_SHOW_ICON: {"selector": BooleanSelector()},
                    },
                )
            ),
            vol.Required(
                CONF_PERSISTENT, default=defaults.get(CONF_PERSISTENT, False)
            ): BooleanSelector(),
            vol.Required(
                CONF_PERSISTENT_CLEAR_ON_ACK,
                default=defaults.get(CONF_PERSISTENT_CLEAR_ON_ACK, True),
            ): BooleanSelector(),
            vol.Required(
                CONF_PERSISTENT_CLEAR_WHEN_ENDED,
                default=defaults.get(CONF_PERSISTENT_CLEAR_WHEN_ENDED, False),
            ): BooleanSelector(),
        }
    )


def _group_data(user_input: dict[str, Any]) -> tuple[dict[str, Any], str | None]:
    """Return a notifier group's data from its form, or an error key."""
    actions: list[dict[str, Any]] = []
    for item in user_input.get(CONF_ACTIONS) or []:
        action = str(item.get(CONF_ACTION) or "").strip()
        if not action:
            return {}, "action_missing"
        if not action.startswith("notify."):
            action = f"notify.{action}"
        entry: dict[str, Any] = {CONF_ACTION: action}
        for key in (CONF_DATA, CONF_QUIET_DATA):
            if data := item.get(key):
                if not isinstance(data, dict):
                    return {}, "invalid_data"
                entry[key] = data
        if target := str(item.get(CONF_TARGET) or "").strip():
            entry[CONF_TARGET] = target
        # Only settings that differ from the defaults are kept.
        if (mobile := item.get(CONF_MOBILE)) and mobile != MobileFeatures.AUTOMATIC:
            entry[CONF_MOBILE] = mobile
        for key in (CONF_KEEP_ON_ACK, CONF_CLEAR_WHEN_ENDED, CONF_SHOW_ICON):
            if item.get(key):
                entry[key] = True
        actions.append(entry)
    data = {
        CONF_LOUD: user_input[CONF_LOUD],
        CONF_ENTITIES: list(user_input.get(CONF_ENTITIES) or []),
        CONF_ACTIONS: actions,
        CONF_PERSISTENT: user_input[CONF_PERSISTENT],
        CONF_PERSISTENT_CLEAR_ON_ACK: user_input.get(
            CONF_PERSISTENT_CLEAR_ON_ACK, True
        ),
        CONF_PERSISTENT_CLEAR_WHEN_ENDED: user_input.get(
            CONF_PERSISTENT_CLEAR_WHEN_ENDED, False
        ),
    }
    if quiet_entity := user_input.get(CONF_QUIET_ENTITY):
        data[CONF_QUIET_ENTITY] = quiet_entity
    threshold = user_input.get(CONF_QUIET_THRESHOLD, QUIET_THRESHOLD_DEFAULT)
    if threshold != QUIET_THRESHOLD_DEFAULT:
        data[CONF_QUIET_THRESHOLD] = threshold
    if (behaviour := user_input.get(CONF_QUIET_BEHAVIOUR)) == QuietBehaviour.SOFTEN:
        data[CONF_QUIET_BEHAVIOUR] = str(behaviour)
    if not (data[CONF_ENTITIES] or actions or data[CONF_PERSISTENT]):
        return data, "no_members"
    return data, None


class GeneratorSubentryFlowHandler(ConfigSubentryFlow):
    """Create and edit generators (spec §12.3): a menu of the condition kinds,
    then each kind's alert form, with the name template and target criteria."""

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> SubentryFlowResult:
        """Choose the kind of alert the generator makes."""
        return self.async_show_menu(
            step_id="user",
            menu_options=[kind.value for kind in AlertKind if kind in GENERATOR_KINDS],
        )

    async def async_step_state(
        self, user_input: dict[str, Any] | None = None
    ) -> SubentryFlowResult:
        """Create a generator of state alerts."""
        return await self._async_step_generator(AlertKind.STATE, user_input)

    async def async_step_template(
        self, user_input: dict[str, Any] | None = None
    ) -> SubentryFlowResult:
        """Create a generator of template alerts."""
        return await self._async_step_generator(AlertKind.TEMPLATE, user_input)

    async def async_step_on_off(
        self, user_input: dict[str, Any] | None = None
    ) -> SubentryFlowResult:
        """Create a generator of on/off alerts."""
        return await self._async_step_generator(AlertKind.ON_OFF, user_input)

    async def async_step_threshold(
        self, user_input: dict[str, Any] | None = None
    ) -> SubentryFlowResult:
        """Create a generator of threshold alerts."""
        return await self._async_step_generator(AlertKind.THRESHOLD, user_input)

    async def async_step_alert_state(
        self, user_input: dict[str, Any] | None = None
    ) -> SubentryFlowResult:
        """Create a generator of alert state alerts."""
        return await self._async_step_generator(AlertKind.ALERT_STATE, user_input)

    async def async_step_reconfigure(
        self, user_input: dict[str, Any] | None = None
    ) -> SubentryFlowResult:
        """Edit a generator with its kind's form; the kind can't be changed."""
        kind = AlertKind(self._get_reconfigure_subentry().data[CONF_KIND])
        return await self._async_step_generator(kind, user_input, reconfigure=True)

    async def async_step_reconfigure_state(
        self, user_input: dict[str, Any] | None = None
    ) -> SubentryFlowResult:
        """Edit a generator of state alerts."""
        return await self._async_step_generator(AlertKind.STATE, user_input, True)

    async def async_step_reconfigure_template(
        self, user_input: dict[str, Any] | None = None
    ) -> SubentryFlowResult:
        """Edit a generator of template alerts."""
        return await self._async_step_generator(AlertKind.TEMPLATE, user_input, True)

    async def async_step_reconfigure_on_off(
        self, user_input: dict[str, Any] | None = None
    ) -> SubentryFlowResult:
        """Edit a generator of on/off alerts."""
        return await self._async_step_generator(AlertKind.ON_OFF, user_input, True)

    async def async_step_reconfigure_threshold(
        self, user_input: dict[str, Any] | None = None
    ) -> SubentryFlowResult:
        """Edit a generator of threshold alerts."""
        return await self._async_step_generator(AlertKind.THRESHOLD, user_input, True)

    async def async_step_reconfigure_alert_state(
        self, user_input: dict[str, Any] | None = None
    ) -> SubentryFlowResult:
        """Edit a generator of alert state alerts."""
        return await self._async_step_generator(
            AlertKind.ALERT_STATE, user_input, True
        )

    async def _async_step_generator(
        self,
        kind: AlertKind,
        user_input: dict[str, Any] | None,
        reconfigure: bool = False,
    ) -> SubentryFlowResult:
        """Show a kind's generator form, and create or update the generator."""
        subentry = self._get_reconfigure_subentry() if reconfigure else None
        errors: dict[str, str] = {}
        if user_input is not None:
            user_input = _flatten(user_input)
            name = user_input[CONF_NAME].strip()
            if name_in_use(
                self._get_entry(),
                SUBENTRY_GENERATOR,
                name,
                subentry.subentry_id if subentry else None,
            ):
                errors[CONF_NAME] = "name_exists"
            try:
                data = _generator_data(kind, user_input)
            except _InvalidRelationship:
                errors["base"] = "relationship_target"
            except _InvalidThrottle:
                errors["base"] = "invalid_throttle"
            except ValueError:
                errors["base"] = "invalid_schedule"
            else:
                if error := await async_check_generator(
                    self.hass, kind, data
                ) or check_generator_references(
                    Definitions.from_entry(self.hass, self._get_entry()),
                    subentry.subentry_id if subentry else None,
                    data,
                ):
                    errors["base"] = error
            if not errors:
                if subentry is None:
                    return self.async_create_entry(title=name, data=data)
                return self.async_update_and_abort(
                    self._get_entry(), subentry, title=name, data=data
                )

        if user_input is not None:
            defaults = user_input
        elif subentry is not None:
            defaults = {
                CONF_NAME: subentry.title,
                **_alert_form_defaults(subentry.data),
                **_generator_placement_defaults(subentry.data),
            }
        else:
            defaults = {}
        return self.async_show_form(
            step_id=f"reconfigure_{kind}" if reconfigure else kind.value,
            data_schema=_alert_schema(
                kind,
                defaults,
                self._get_entry(),
                await _async_option_labels(self.hass),
                generator=True,
                own_generator=subentry.subentry_id if subentry else None,
            ),
            errors=errors,
            description_placeholders=(
                {
                    "targets": _generator_targets(self.hass, subentry.subentry_id),
                    "referrers": _generator_referrers(
                        self.hass, self._get_entry(), subentry.subentry_id
                    ),
                }
                if subentry
                else None
            ),
        )


def _generator_data(kind: AlertKind, user_input: dict[str, Any]) -> dict[str, Any]:
    """Return a generator's subentry data from its submitted form (the name is
    the title): the alert configuration, the name template, and the targets."""
    alert_input = dict(user_input)
    if kind is AlertKind.STATE:
        alert_input[CONF_ENTITY_ID] = PLACEHOLDER_TARGET
    elif kind is AlertKind.ALERT_STATE:
        alert_input[CONF_ALERT] = PLACEHOLDER_TARGET
    data: dict[str, Any] = {CONF_KIND: kind, **_alert_data(kind, alert_input)}
    for key in (CONF_ENTITY_ID, CONF_ALERT, CONF_SUBJECT_ENTITY, CONF_SUPERSEDES):
        data.pop(key, None)
    if supersedes := [
        _generator_relationship(rel)
        for rel in user_input.get(CONF_SUPERSEDES) or []
        if isinstance(rel, dict)
        and (rel.get(CONF_GENERATOR) or rel.get(CONF_ALERT) or rel.get(CONF_PROPAGATION))
    ]:
        data[CONF_SUPERSEDES] = supersedes
    if name_template := (user_input.get(CONF_NAME_TEMPLATE) or "").strip():
        data[CONF_NAME_TEMPLATE] = name_template
    targets: dict[str, Any] = {}
    for key, value in (user_input.get(CONF_TARGETS) or {}).items():
        if isinstance(value, str):
            value = value.strip()
        elif isinstance(value, list):
            value = [
                item
                for item in (
                    item.strip() if isinstance(item, str) else item
                    for item in value
                )
                if item not in (None, "")
            ]
        if value not in (None, "", []):
            targets[key] = value
    data[CONF_TARGETS] = targets
    if placement := _generator_placement(user_input):
        data[CONF_PLACEMENT] = placement
    return data


class _InvalidRelationship(ValueError):
    """A generator's relationship names neither, or both, a generator and an
    alert."""


def _generator_relationship(rel: dict[str, Any]) -> dict[str, Any]:
    """Return a generator's submitted relationship as stored: to a generator
    or to a fixed alert, with its propagation."""
    other = rel.get(CONF_GENERATOR) or None
    alert = rel.get(CONF_ALERT) or None
    if (other is None) == (alert is None):
        raise _InvalidRelationship
    if alert is not None:
        return _relationship(rel)
    relationship = _relationship({**rel, CONF_ALERT: other})
    del relationship[CONF_ALERT]
    return {CONF_GENERATOR: other, **relationship}


def _generator_referrers(
    hass: HomeAssistant, entry: ConfigEntry, subentry_id: str
) -> str:
    """Return the names of the generators and alerts whose relationships refer
    to a generator or its alerts, for its edit form."""
    own = generator_node(subentry_id)
    defs = Definitions.from_entry(hass, entry)
    edges = defs.edges()
    names = sorted(
        other.title
        for other_id, other in entry.subentries.items()
        if other_id != subentry_id
        and own
        in edges.get(
            generator_node(other_id)
            if other.subentry_type == SUBENTRY_GENERATOR
            else alert_entity_id(hass, other_id) or "",
            [],
        )
    )
    return _referrers_text(hass, names, "forms.generator_referrers")


def _generator_targets(hass: HomeAssistant, subentry_id: str) -> str:
    """Return a generator's current targets, for its edit form."""
    manager: GeneratorManager | None = hass.data.get(DOMAIN, {}).get(DATA_GENERATORS)
    generator = manager.generators.get(subentry_id) if manager else None
    targets = generator.targets if generator else []
    phrases = get_phrases(hass)
    if not targets:
        return phrases.text("forms.no_targets")
    shown = list(targets[:10])
    if len(targets) > 10:
        shown.append(phrases.plural("forms.more_targets", len(targets) - 10))
    return phrases.and_list(shown)


class NotifierGroupSubentryFlowHandler(ConfigSubentryFlow):
    """Create and edit notifier groups (spec §9.3)."""

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> SubentryFlowResult:
        """Create a notifier group."""
        return await self._async_step_group(user_input)

    async def async_step_reconfigure(
        self, user_input: dict[str, Any] | None = None
    ) -> SubentryFlowResult:
        """Edit a notifier group."""
        return await self._async_step_group(user_input, reconfigure=True)

    async def _async_step_group(
        self, user_input: dict[str, Any] | None, reconfigure: bool = False
    ) -> SubentryFlowResult:
        subentry = self._get_reconfigure_subentry() if reconfigure else None
        errors: dict[str, str] = {}
        if user_input is not None:
            name = user_input[CONF_NAME].strip()
            if name_in_use(
                self._get_entry(),
                SUBENTRY_NOTIFIER_GROUP,
                name,
                subentry.subentry_id if subentry else None,
            ):
                errors[CONF_NAME] = "name_exists"
            data, error = _group_data(user_input)
            if error:
                errors["base"] = error
            if not errors:
                if subentry is None:
                    return self.async_create_entry(title=name, data=data)
                return self.async_update_and_abort(
                    self._get_entry(), subentry, title=name, data=data
                )

        if user_input is not None:
            defaults = user_input
        elif subentry is not None:
            defaults = {CONF_NAME: subentry.title, **subentry.data}
        else:
            defaults = {}
        return self.async_show_form(
            step_id="reconfigure" if reconfigure else "user",
            data_schema=_group_schema(
                self.hass, defaults, await _async_option_labels(self.hass)
            ),
            errors=errors,
        )
