"""Tests for the alert's icon on mobile notifications (spec §9.3, issue #41)."""

from __future__ import annotations

from typing import Any

from homeassistant.core import HomeAssistant, ServiceCall
from pytest_homeassistant_custom_component.common import async_mock_service

from custom_components.alert_redux.notifier import (
    ActionMember,
    MobileFeatures,
    Notification,
)
from custom_components.alert_redux.notifier.members import async_deliver
from custom_components.alert_redux.notifier.model import (
    GroupConfig,
    member_from_dict,
    member_to_dict,
    notification_from_dict,
    notification_to_dict,
)

from .conftest import SetupAlerts, alert_subentry, group_subentry

DOOR = "alert_redux.back_door_open"
DEFAULTS = {"default_groups": ["phones"]}


def _icon(call: ServiceCall) -> str | None:
    return call.data.get("data", {}).get("notification_icon")


async def _fire(hass: HomeAssistant, entity_id: str = DOOR) -> None:
    await hass.services.async_call(
        "alert_redux", "fire", {"entity_id": entity_id}, blocking=True
    )
    await hass.async_block_till_done()


async def test_members_set_to_show_it_get_the_icon(
    hass: HomeAssistant, setup_alerts: SetupAlerts
) -> None:
    """Only mobile app members set to show the icon get it, on every
    notification of the firing, the done one too."""
    shown = async_mock_service(hass, "notify", "mobile_app_android")
    unset = async_mock_service(hass, "notify", "mobile_app_iphone")
    telegram = async_mock_service(hass, "notify", "telegram")
    not_mobile = async_mock_service(hass, "notify", "mobile_app_old")
    await setup_alerts(
        alert_subentry("Back Door Open", icon="mdi:door-open"),
        group_subentry(
            "Phones",
            "phones",
            actions=[
                {"action": "notify.mobile_app_android", "show_icon": True},
                {"action": "notify.mobile_app_iphone"},
                {"action": "notify.telegram", "show_icon": True},
                {
                    "action": "notify.mobile_app_old",
                    "mobile": "none",
                    "show_icon": True,
                },
            ],
        ),
        options=DEFAULTS,
    )
    await _fire(hass)
    await hass.services.async_call(
        "alert_redux", "dismiss", {"entity_id": DOOR}, blocking=True
    )
    await hass.async_block_till_done()

    assert [_icon(call) for call in shown] == ["mdi:door-open", "mdi:door-open"]
    assert [_icon(call) for call in unset] == [None, None]
    assert all(_icon(call) is None for call in (*telegram, *not_mobile))


async def test_the_priority_icon_when_the_alert_has_none(
    hass: HomeAssistant, setup_alerts: SetupAlerts
) -> None:
    phone = async_mock_service(hass, "notify", "mobile_app_phone")
    await setup_alerts(
        alert_subentry("Back Door Open", priority="critical"),
        group_subentry(
            "Phones",
            "phones",
            actions=[{"action": "notify.mobile_app_phone", "show_icon": True}],
        ),
        options=DEFAULTS,
    )
    await _fire(hass)
    assert _icon(phone[0]) == "mdi:alert-octagon"


async def test_the_members_own_icon_wins_and_icon_is_a_variable(
    hass: HomeAssistant, setup_alerts: SetupAlerts
) -> None:
    """A member's own notification_icon wins; data and messages can use {{ icon }}."""
    pinned = async_mock_service(hass, "notify", "mobile_app_pinned")
    templated = async_mock_service(hass, "notify", "mobile_app_templated")
    await setup_alerts(
        alert_subentry("Back Door Open", icon="mdi:door-open", message="{{ icon }}"),
        group_subentry(
            "Phones",
            "phones",
            actions=[
                {
                    "action": "notify.mobile_app_pinned",
                    "data": {"notification_icon": "mdi:home"},
                    "show_icon": True,
                },
                {
                    "action": "notify.mobile_app_templated",
                    "data": {"notification_icon": "{{ icon }}"},
                },
            ],
        ),
        options=DEFAULTS,
    )
    await _fire(hass)
    assert _icon(pinned[0]) == "mdi:home"
    assert _icon(templated[0]) == "mdi:door-open"
    assert pinned[0].data["message"] == "mdi:door-open"


async def test_only_material_design_icons_are_sent(hass: HomeAssistant) -> None:
    """The app shows no icon at all for one it doesn't know: send none instead."""
    phone = async_mock_service(hass, "notify", "mobile_app_phone")
    member = ActionMember("mobile_app_phone", show_icon=True)
    for icon in ("hass:bell", "mdi:bell", None):
        await async_deliver(hass, member, Notification("T", "M", "k", icon=icon), "k")
    assert [_icon(call) for call in phone] == [None, "mdi:bell", None]


async def test_a_softened_delivery_keeps_the_icon(hass: HomeAssistant) -> None:
    phone = async_mock_service(hass, "notify", "mobile_app_phone")
    member = ActionMember(
        "mobile_app_phone", quiet_data={"channel": "quiet"}, show_icon=True
    )
    notification = Notification("T", "M", "k", icon="mdi:bell")
    await async_deliver(hass, member, notification, "k", soft=True)
    assert phone[0].data["data"] == {
        "channel": "quiet",
        "notification_icon": "mdi:bell",
        "tag": "k",
    }


def test_the_icon_and_the_setting_survive_storage() -> None:
    """A retried or held notification keeps its icon, and members their setting;
    older records have neither."""
    notification = Notification("T", "M", "k", icon="mdi:bell")
    stored: dict[str, Any] = notification_to_dict(notification)
    assert notification_from_dict(stored) == notification
    del stored["icon"]
    assert notification_from_dict(stored).icon is None

    member = ActionMember("all_phones", mobile=MobileFeatures.ALL, show_icon=True)
    stored = member_to_dict(member)
    assert member_from_dict(stored) == member
    del stored["show_icon"]
    assert member_from_dict(stored).show_icon is False


def test_the_group_setting() -> None:
    group = GroupConfig.from_dict(
        "phones",
        "Phones",
        {
            "actions": [
                {"action": "notify.mobile_app_a", "show_icon": True},
                {"action": "notify.mobile_app_b"},
            ]
        },
    )
    assert [m.show_icon for m in group.members] == [True, False]
