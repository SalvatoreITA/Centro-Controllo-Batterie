"""Entità base condivisa (CoordinatorEntity)."""

from __future__ import annotations

from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, MANUFACTURER, MODEL, VERSION
from .coordinator import BatteryCoordinator


class DomHouseEntity(CoordinatorEntity[BatteryCoordinator]):
    """Base: raggruppa tutte le entità sotto un unico device."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: BatteryCoordinator, key: str) -> None:
        """Inizializza unique_id, translation_key e il device condiviso."""
        super().__init__(coordinator)
        self._attr_unique_id = f"{coordinator.entry_id}_{key}"
        self._attr_translation_key = key
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, coordinator.entry_id)},
            name=coordinator.appliance_name,
            manufacturer=MANUFACTURER,
            model=MODEL,
            sw_version=VERSION,
            configuration_url="https://www.domhouse.it",
        )
