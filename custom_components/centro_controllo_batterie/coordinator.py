"""Coordinator del Centro Controllo Batterie.

Sulla falsariga di 'domhouse_elettrodomestici': un unico coordinator tiene lo
stato e PERSISTE su Store i valori regolabili a runtime (soglia, orari,
interruttori notifiche). Le entità (number/time/switch/sensor/binary_sensor)
sono dei CoordinatorEntity che leggono da qui e scrivono tramite i setter.
"""

from __future__ import annotations

import logging
from datetime import time as dt_time
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.event import async_track_state_change_event
from homeassistant.helpers.storage import Store
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator
from homeassistant.util import dt as dt_util

from .const import (
    CONF_END,
    CONF_SENSORS,
    CONF_START,
    CONF_THRESHOLD,
    DEFAULT_END,
    DEFAULT_START,
    DEFAULT_THRESHOLD,
    DOMAIN,
    EVENT_SCARICHE,
)

_LOGGER = logging.getLogger(__name__)


class BatteryCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Stato + persistenza per un'istanza di Centro Controllo Batterie."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry, store: Store) -> None:
        """Inizializza il coordinator (event-driven, nessun polling)."""
        super().__init__(hass, _LOGGER, name=entry.title, update_interval=None)
        self._entry = entry
        self.entry_id = entry.entry_id
        self.appliance_name = entry.title
        self._store = store

        cfg = {**entry.data, **entry.options}
        self._monitored: list[str] = list(cfg.get(CONF_SENSORS, []))

        # Valori regolabili a runtime (default da config, poi sovrascritti da Store)
        self.threshold: float = float(cfg.get(CONF_THRESHOLD, DEFAULT_THRESHOLD))
        self.time_start: str = cfg.get(CONF_START, DEFAULT_START)
        self.time_end: str = cfg.get(CONF_END, DEFAULT_END)
        self.notify_google: bool = True
        self.notify_alexa: bool = True
        self.notify_push: bool = True

        self._unsub = None
        self._last_low_key: tuple | None = None

    @property
    def monitored(self) -> list[str]:
        """Sensori batteria monitorati."""
        return self._monitored

    # --------------------------------------------------------------- lifecycle
    async def async_setup(self) -> None:
        """Carica lo stato persistito, aggancia i sensori, primo calcolo."""
        await self._async_load()
        if self._monitored:
            self._unsub = async_track_state_change_event(
                self.hass, self._monitored, self._handle_state_event
            )
        await self.async_refresh()
        self._last_low_key = self._low_key(self.data or {})

    async def async_shutdown_coordinator(self) -> None:
        """Sgancia i listener."""
        if self._unsub:
            self._unsub()
            self._unsub = None

    async def _async_load(self) -> None:
        data = await self._store.async_load()
        if not data:
            return
        self.threshold = float(data.get("threshold", self.threshold))
        self.time_start = data.get("time_start", self.time_start)
        self.time_end = data.get("time_end", self.time_end)
        self.notify_google = bool(data.get("notify_google", self.notify_google))
        self.notify_alexa = bool(data.get("notify_alexa", self.notify_alexa))
        self.notify_push = bool(data.get("notify_push", self.notify_push))

    async def _async_save(self) -> None:
        await self._store.async_save(
            {
                "threshold": self.threshold,
                "time_start": self.time_start,
                "time_end": self.time_end,
                "notify_google": self.notify_google,
                "notify_alexa": self.notify_alexa,
                "notify_push": self.notify_push,
            }
        )

    # ------------------------------------------------------------------ calcolo
    def _compute(self) -> dict[str, Any]:
        ent_reg = er.async_get(self.hass)
        low: list[dict[str, Any]] = []
        allb: list[dict[str, Any]] = []
        for entity_id in self._monitored:
            st = self.hass.states.get(entity_id)
            entry = ent_reg.async_get(entity_id)
            # Usa il "Nome" impostato dall'utente sull'entità (senza prefisso
            # device/zona). Fallback: friendly_name, poi entity_id.
            if entry and entry.name:
                name = entry.name
            elif st:
                name = st.attributes.get("friendly_name", entity_id)
            else:
                name = entity_id
            level: int | None = None
            if st is not None and st.state not in ("unknown", "unavailable", "", None):
                try:
                    level = int(float(st.state))
                except (ValueError, TypeError):
                    level = None
            allb.append({"name": name, "level": level, "entity_id": entity_id})
            if level is not None and level <= self.threshold:
                low.append({"name": name, "level": level, "entity_id": entity_id})
        low.sort(key=lambda item: item["level"])
        allb.sort(key=lambda item: (item["level"] is None, item["level"] if item["level"] is not None else 999))
        return {
            "count": len(low),
            "low": low,
            "all": allb,
            "message": ", ".join(f"{b['name']} {b['level']}%" for b in low),
        }

    async def _async_update_data(self) -> dict[str, Any]:
        """Event-driven: ritorna semplicemente il calcolo corrente."""
        return self._compute()

    @callback
    def _handle_state_event(self, event) -> None:
        self._push(self._compute())

    @staticmethod
    def _low_key(data: dict[str, Any]) -> tuple:
        return tuple(b["entity_id"] for b in data.get("low", []))

    def _in_window(self) -> bool:
        """True se l'ora attuale è nella finestra notifiche (gestisce la mezzanotte)."""
        now = dt_util.now().strftime("%H:%M:%S")
        start, end = self.time_start, self.time_end
        if start <= end:
            return start <= now <= end
        return now >= start or now <= end

    @callback
    def _push(self, data: dict[str, Any]) -> None:
        """Aggiorna le entità e lancia l'evento quando cambia l'elenco scariche."""
        self.async_set_updated_data(data)
        key = self._low_key(data)
        if self._last_low_key is None:
            self._last_low_key = key
            return
        if key != self._last_low_key:
            self._last_low_key = key
            if data.get("count", 0) > 0:
                self._fire_event(data)

    @callback
    def _fire_event(self, data: dict[str, Any]) -> None:
        """Evento per il blueprint, con i flag canale già calcolati (switch + fascia oraria)."""
        in_win = self._in_window()
        self.hass.bus.async_fire(
            EVENT_SCARICHE,
            {
                "entry_id": self.entry_id,
                "name": self.appliance_name,
                "message": data.get("message", ""),
                "count": data.get("count", 0),
                "lista": [f"{b['name']} {b['level']}%" for b in data.get("low", [])],
                "google": bool(self.notify_google and in_win),
                "alexa": bool(self.notify_alexa and in_win),
                "push": bool(self.notify_push),
            },
        )

    # ------------------------------------------------------------------- setter
    async def async_set_threshold(self, value: float) -> None:
        """Imposta la soglia (da entità number), ricalcola e persiste."""
        self.threshold = float(value)
        self._push(self._compute())
        await self._async_save()

    async def async_set_time(self, which: str, value: dt_time) -> None:
        """Imposta orario inizio/fine (da entità time) e persiste."""
        iso = value.strftime("%H:%M:%S")
        if which == "start":
            self.time_start = iso
        else:
            self.time_end = iso
        self._push(self._compute())
        await self._async_save()

    async def async_set_notify(self, channel: str, enabled: bool) -> None:
        """Abilita/disabilita un canale di notifica (da entità switch) e persiste."""
        setattr(self, f"notify_{channel}", bool(enabled))
        self._push(self._compute())
        await self._async_save()
