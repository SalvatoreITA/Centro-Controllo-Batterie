"""Interruttori canali notifica (stato nel coordinator)."""

from __future__ import annotations

from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import (
    DOMAIN,
    KEY_NOTIFY_ALEXA,
    KEY_NOTIFY_GOOGLE,
    KEY_NOTIFY_PUSH,
)
from .entity import DomHouseEntity


async def async_setup_entry(
    hass: HomeAssistant, entry, async_add_entities: AddEntitiesCallback
) -> None:
    """Configura i tre switch dei canali di notifica."""
    coordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        [
            NotificaSwitch(coordinator, KEY_NOTIFY_GOOGLE, "mdi:google-assistant", "google"),
            NotificaSwitch(coordinator, KEY_NOTIFY_ALEXA, "mdi:microphone", "alexa"),
            NotificaSwitch(coordinator, KEY_NOTIFY_PUSH, "mdi:cellphone-message", "push"),
        ]
    )


class NotificaSwitch(DomHouseEntity, SwitchEntity):
    """Interruttore di canale, letto dal blueprint delle notifiche."""

    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, coordinator, key: str, icon: str, channel: str) -> None:
        super().__init__(coordinator, key)
        self._attr_icon = icon
        self._channel = channel

    @property
    def is_on(self) -> bool:
        return bool(getattr(self.coordinator, f"notify_{self._channel}"))

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self.coordinator.async_set_notify(self._channel, True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self.coordinator.async_set_notify(self._channel, False)
