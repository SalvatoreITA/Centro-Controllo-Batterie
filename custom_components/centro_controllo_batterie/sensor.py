"""Sensore 'Batterie Scariche' (dal coordinator)."""

from __future__ import annotations

from typing import Any

from homeassistant.components.sensor import SensorEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN, KEY_LOW
from .entity import DomHouseEntity


async def async_setup_entry(
    hass: HomeAssistant, entry, async_add_entities: AddEntitiesCallback
) -> None:
    """Configura il sensore batterie scariche."""
    coordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([BatterieScaricheSensor(coordinator)])


class BatterieScaricheSensor(DomHouseEntity, SensorEntity):
    """Stato = numero di batterie scariche; elenco negli attributi."""

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, KEY_LOW)

    @property
    def native_value(self) -> int:
        return (self.coordinator.data or {}).get("count", 0)

    @property
    def icon(self) -> str:
        return "mdi:battery-alert" if self.native_value else "mdi:battery-check"

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        data = self.coordinator.data or {}
        low = data.get("low", [])
        return {
            "batterie": data.get("message", ""),
            "lista": [f"{b['name']} {b['level']}%" for b in low],
            "entita": [b["entity_id"] for b in low],
            "conteggio": data.get("count", 0),
            "soglia": self.coordinator.threshold,
            "batterie_tutte": data.get("all", []),
        }
