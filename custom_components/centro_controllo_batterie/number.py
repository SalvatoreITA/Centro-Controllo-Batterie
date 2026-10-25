"""Entità number 'Soglia Alert Batteria' (valore nel coordinator)."""

from __future__ import annotations

from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.const import PERCENTAGE, EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN, KEY_THRESHOLD, MAX_THRESHOLD, MIN_THRESHOLD
from .entity import DomHouseEntity


async def async_setup_entry(
    hass: HomeAssistant, entry, async_add_entities: AddEntitiesCallback
) -> None:
    """Configura l'entità soglia."""
    coordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([SogliaAlertNumber(coordinator)])


class SogliaAlertNumber(DomHouseEntity, NumberEntity):
    """Soglia % sotto la quale una batteria è considerata scarica."""

    _attr_native_min_value = MIN_THRESHOLD
    _attr_native_max_value = MAX_THRESHOLD
    _attr_native_step = 1
    _attr_native_unit_of_measurement = PERCENTAGE
    _attr_mode = NumberMode.SLIDER
    _attr_icon = "mdi:battery-alert-variant-outline"
    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, KEY_THRESHOLD)

    @property
    def native_value(self) -> float:
        return self.coordinator.threshold

    async def async_set_native_value(self, value: float) -> None:
        await self.coordinator.async_set_threshold(value)
