"""Serve the bundled Lovelace card(s) and register them with the dashboard.

The card bundle lives inside the integration package, so a single HACS install of the
integration delivers both. On setup we expose the bundle directory via a static path,
then register the card as a Lovelace *resource* (storage-mode dashboards). Where we
can't write resources (YAML-mode dashboards, where they're a read-only list, or no
Lovelace at all), we fall back to ``add_extra_js_url``, which loads the module in
every frontend page, out of sight of the dashboard's resource list.

The resource URL carries a ``?v=<version>`` query so that browsers pick up a new
bundle after an upgrade; an existing resource pointing at an older version is updated
in place rather than duplicated.

Browsers only load dashboard resources when the page loads, so after an install or
upgrade the new card isn't used until the page is refreshed. We can't do that from
here: instead a persistent notification asks for it, once per version, and the card
itself offers a reload when its version differs from ours (``alert_redux/info``).
"""

from __future__ import annotations

import logging
from pathlib import Path

from typing import Any

import voluptuous as vol

from homeassistant.components import persistent_notification, websocket_api
from homeassistant.components.frontend import DATA_EXTRA_MODULE_URL, add_extra_js_url
from homeassistant.components.http import StaticPathConfig
from homeassistant.components.lovelace.const import LOVELACE_DATA
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import entity_registry as er
from homeassistant.loader import async_get_integration

from .const import CARD_URL, CARD_URL_BASE, DOMAIN
from .phrases import DATA_PHRASES, get_phrases
from .store import AlertStore

_LOGGER = logging.getLogger(__name__)

_DATA_REGISTERED = "frontend_registered"

# With a hyphen, which no object ID has, so that it can't be an alert's
# notification (alert_redux_<object ID>, notifications.lifecycle_key).
REFRESH_NOTIFICATION_ID = f"{DOMAIN}-card_updated"
# The ID used before, which an alert named "Card Updated" would share.
_LEGACY_REFRESH_NOTIFICATION_ID = f"{DOMAIN}_card_updated"


@callback
def async_setup_websocket(hass: HomeAssistant) -> None:
    """Register the websocket commands the cards use."""
    websocket_api.async_register_command(hass, _websocket_info)
    websocket_api.async_register_command(hass, _websocket_phrases)


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/info"})
@websocket_api.async_response
async def _websocket_info(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Return the integration's version, which the card compares with its own."""
    integration = await async_get_integration(hass, DOMAIN)
    connection.send_result(msg["id"], {"version": str(integration.version)})


@websocket_api.websocket_command(
    {vol.Required("type"): f"{DOMAIN}/phrases", vol.Required("language"): str}
)
@callback
def _websocket_phrases(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Return the cards' phrases for a user's language (spec §12.5).

    They're whole, with English for any the language lacks. The language
    returned is the one they're in: English, if the user's has none.
    """
    book = hass.data[DOMAIN][DATA_PHRASES]
    language, phrases = book.card_phrases(msg["language"])
    connection.send_result(msg["id"], {"language": language, "phrases": phrases})


async def async_register_frontend(hass: HomeAssistant, store: AlertStore) -> None:
    """Serve the card bundle and make dashboards load it, once per HA run.

    Problems with the card's resource are logged, not raised, since the card is
    optional; a failure to serve the bundle at all is a bug, and is raised.
    """
    data = hass.data.setdefault(DOMAIN, {})
    if data.get(_DATA_REGISTERED):
        return

    # http is a hard dependency, so a failure here is a bug: let it surface.
    await hass.http.async_register_static_paths(
        [StaticPathConfig(CARD_URL_BASE, str(Path(__file__).parent / "frontend"), False)]
    )
    # Set now, not once the card is loaded: the path mustn't be served twice, and
    # nothing else here changes before HA restarts.
    data[_DATA_REGISTERED] = True

    integration = await async_get_integration(hass, DOMAIN)
    url = f"{CARD_URL}?v={integration.version}"

    if not await _async_register_lovelace_resource(hass, url):
        # What add_extra_js_url needs, and set up only by the frontend.
        if DATA_EXTRA_MODULE_URL not in hass.data:
            _LOGGER.info("The frontend isn't loaded, so the Alert Redux card isn't")
            return
        add_extra_js_url(hass, url)
        _LOGGER.debug("Loaded Alert Redux card via add_extra_js_url")

    _async_announce_version(hass, store, str(integration.version))


@callback
def _async_announce_version(hass: HomeAssistant, store: AlertStore, version: str) -> None:
    """Ask for a browser refresh the first time this card version is served."""
    if store.card_version == version:
        return
    # Unless it's an alert's: the alerts aren't added yet, but are registered.
    if er.async_get(hass).async_get(f"{DOMAIN}.card_updated") is None:
        persistent_notification.async_dismiss(hass, _LEGACY_REFRESH_NOTIFICATION_ID)
    phrases = get_phrases(hass)
    persistent_notification.async_create(
        hass,
        phrases.text("card_updated.message", version=version),
        title=phrases.text("card_updated.title"),
        notification_id=REFRESH_NOTIFICATION_ID,
    )
    store.set_card_version(version)


async def _async_register_lovelace_resource(hass: HomeAssistant, url: str) -> bool:
    """Add or update the card as a storage-mode Lovelace resource.

    Returns False if we can't manage the resource (no Lovelace, resources kept in
    YAML, or an error from the resource collection), so the caller can fall back to
    another loading mechanism.
    """
    lovelace = hass.data.get(LOVELACE_DATA)
    if lovelace is None or lovelace.resource_mode != "storage":
        # In YAML mode resources are a read-only list, which the user can reload.
        # Should they also list the card there, the card guards its definitions, so
        # loading it twice is harmless.
        return False

    resources = lovelace.resources
    try:
        # async_items() sees nothing until the collection is loaded, and we'd then
        # create a duplicate of a resource that's already there. Marking it loaded
        # is what HA does itself, and stops it loading the collection again.
        if not resources.loaded:
            await resources.async_load()
            resources.loaded = True

        for item in resources.async_items():
            if (item.get("url") or "").split("?")[0] != CARD_URL:
                continue
            if item["url"] != url:
                await resources.async_update_item(
                    item["id"], {"res_type": "module", "url": url}
                )
                _LOGGER.info("Updated Lovelace resource to %s", url)
            return True

        await resources.async_create_item({"res_type": "module", "url": url})
        _LOGGER.info("Registered Lovelace resource %s", url)
    except (HomeAssistantError, vol.Invalid):
        _LOGGER.warning(
            "Could not register the Alert Redux card as a Lovelace resource; "
            "loading it in every page instead",
            exc_info=True,
        )
        return False
    except Exception:  # noqa: BLE001 - the card is optional; never block setup
        _LOGGER.exception(
            "Unexpected error registering the Alert Redux card as a Lovelace "
            "resource; loading it in every page instead"
        )
        return False
    return True
