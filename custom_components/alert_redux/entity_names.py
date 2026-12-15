"""Entity names made from a translation and a name that can change (spec §12.5).

The proxy snooze button ("Snooze <alert>") and the generator sensor ("Alert
Redux generator <generator>") follow renames. Home Assistant's own
`translation_key` naming fills in `translation_placeholders` only once: the
name is cached, so a rename wouldn't show. Instead, these entities override
`name` and look the pattern up here, from the translations Home Assistant has
already loaded for the platform, as its own naming does: the name in Home
Assistant's language, and an entity ID in the language Home Assistant makes
entity IDs in.
"""

from __future__ import annotations

from homeassistant.helpers.entity import Entity

from .const import DOMAIN


def translated_name(
    entity: Entity,
    key: str,
    default: str,
    *,
    object_id: bool = False,
    **placeholders: str,
) -> str:
    """Return the entity's name from the translation of `key`, filled in.

    `default` is the English pattern, used before the entity is added to its
    platform, or when the translation is missing or doesn't fit the
    placeholders. With `object_id`, the pattern is in the language Home
    Assistant makes entity IDs in, which is English for some languages.
    """
    pattern = None
    if (platform_data := entity.platform_data) is not None:
        translations = (
            platform_data.object_id_platform_translations
            if object_id
            else platform_data.platform_translations
        )
        pattern = translations.get(
            f"component.{DOMAIN}.entity.{platform_data.domain}.{key}.name"
        )
    if pattern:
        try:
            return pattern.format(**placeholders)
        except (KeyError, IndexError, ValueError):
            pass
    return default.format(**placeholders)
