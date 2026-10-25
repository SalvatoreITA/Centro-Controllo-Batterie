"""Config flow per Centro Controllo Batterie (stile domhouse_elettrodomestici)."""

from __future__ import annotations

from typing import Any

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.config_entries import ConfigEntry, ConfigFlowResult
from homeassistant.const import CONF_NAME
from homeassistant.core import callback
from homeassistant.helpers import selector

from .const import (
    CONF_END,
    CONF_SENSORS,
    CONF_START,
    CONF_THRESHOLD,
    DEFAULT_END,
    DEFAULT_NAME,
    DEFAULT_START,
    DEFAULT_THRESHOLD,
    DOMAIN,
    MAX_THRESHOLD,
    MIN_THRESHOLD,
)

_NAME_SELECTOR = selector.TextSelector()
_SENSORS_SELECTOR = selector.EntitySelector(
    selector.EntitySelectorConfig(domain="sensor", multiple=True)
)
_PCT_SELECTOR = selector.NumberSelector(
    selector.NumberSelectorConfig(
        min=MIN_THRESHOLD,
        max=MAX_THRESHOLD,
        step=1,
        mode=selector.NumberSelectorMode.BOX,
        unit_of_measurement="%",
    )
)
_TIME_SELECTOR = selector.TimeSelector()


def _schema(defaults: dict[str, Any], *, with_name: bool) -> vol.Schema:
    """Schema del form, precompilando i valori correnti."""
    fields: dict[Any, Any] = {}
    if with_name:
        fields[vol.Required(CONF_NAME, default=defaults.get(CONF_NAME, DEFAULT_NAME))] = _NAME_SELECTOR
    fields[vol.Required(CONF_SENSORS, default=defaults.get(CONF_SENSORS, []))] = _SENSORS_SELECTOR
    return vol.Schema(fields)


class CentroControlloBatterieConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Configurazione iniziale via UI."""

    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Primo (e unico) passo di setup."""
        if user_input is not None:
            name = user_input.pop(CONF_NAME)
            return self.async_create_entry(title=name, data={CONF_NAME: name, **user_input})
        return self.async_show_form(step_id="user", data_schema=_schema({}, with_name=True))

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> config_entries.OptionsFlow:
        """Options flow."""
        return DomHouseOptionsFlow(config_entry)


class DomHouseOptionsFlow(config_entries.OptionsFlow):
    """Modifica la lista dei sensori monitorati."""

    def __init__(self, config_entry: ConfigEntry) -> None:
        """Inizializza l'options flow."""
        self._entry = config_entry

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Modifica le opzioni."""
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)

        current = {**self._entry.data, **self._entry.options}
        schema = vol.Schema(
            {
                vol.Required(CONF_SENSORS, default=current.get(CONF_SENSORS, [])): _SENSORS_SELECTOR,
            }
        )
        return self.async_show_form(step_id="init", data_schema=schema)
