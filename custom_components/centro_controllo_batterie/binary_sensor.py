"""Binary sensor 'Problema Batterie' (dal coordinator)."""

from __future__ import annotations

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN, KEY_PROBLEM
from .entity import DomHouseEntity


async def async_setup_entry(
    hass: HomeAssistant, entry, async_add_entities: AddEntitiesCallback
) -> None:
    """Configura il binary sensor problema batterie."""
    coordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([ProblemaBatterieBinarySensor(coordinator)])


class ProblemaBatterieBinarySensor(DomHouseEntity, BinarySensorEntity):
    """ON = almeno una batteria scarica (device_class battery)."""

    _attr_device_class = BinarySensorDeviceClass.BATTERY

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, KEY_PROBLEM)

    @property
    def is_on(self) -> bool:
        return (self.coordinator.data or {}).get("count", 0) > 0
