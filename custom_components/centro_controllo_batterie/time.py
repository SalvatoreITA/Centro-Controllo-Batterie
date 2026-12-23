"""Entità time per la finestra notifiche (valori nel coordinator)."""

from __future__ import annotations

from datetime import time as dt_time

from homeassistant.components.time import TimeEntity
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN, KEY_END, KEY_START
from .entity import DomHouseEntity


def _parse(value: str) -> dt_time:
    try:
        return dt_time.fromisoformat(value)
    except (ValueError, TypeError):
        return dt_time(0, 0, 0)


async def async_setup_entry(
    hass: HomeAssistant, entry, async_add_entities: AddEntitiesCallback
) -> None:
    """Configura le due entità orario."""
    coordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        [
            NotificaTime(coordinator, KEY_START, "mdi:clock-start", "start"),
            NotificaTime(coordinator, KEY_END, "mdi:clock-end", "end"),
        ]
    )


class NotificaTime(DomHouseEntity, TimeEntity):
    """Orario (solo ora) usato dal blueprint come finestra di notifica."""

    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, coordinator, key: str, icon: str, which: str) -> None:
        super().__init__(coordinator, key)
        self._attr_icon = icon
        self._which = which

    @property
    def native_value(self) -> dt_time:
        value = self.coordinator.time_start if self._which == "start" else self.coordinator.time_end
        return _parse(value)

    async def async_set_value(self, value: dt_time) -> None:
        await self.coordinator.async_set_time(self._which, value)
