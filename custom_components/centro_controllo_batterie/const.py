"""Costanti per l'integrazione Centro Controllo Batterie (DomHouse.it)."""

from __future__ import annotations

from homeassistant.const import Platform

DOMAIN = "centro_controllo_batterie"
VERSION = "1.3.3"
MANUFACTURER = "DomHouse.it"
MODEL = "Centro Controllo Batterie"

# Piattaforme esposte
PLATFORMS: list[Platform] = [
    Platform.BINARY_SENSOR,
    Platform.NUMBER,
    Platform.SENSOR,
    Platform.SWITCH,
    Platform.TIME,
]

# ---- Chiavi di configurazione (config entry data/options) ----
CONF_SENSORS = "sensori"
CONF_THRESHOLD = "soglia"
CONF_START = "orario_inizio"
CONF_END = "orario_fine"

# ---- Default ----
DEFAULT_NAME = "Centro Controllo Batterie"
DEFAULT_THRESHOLD = 20
DEFAULT_START = "09:00:00"
DEFAULT_END = "21:00:00"

# Limiti entità number
MIN_THRESHOLD = 1
MAX_THRESHOLD = 100

# ---- Storage: persistenza dei valori regolati a runtime ----
# (soglia, orari, interruttori notifiche) — chiave effettiva per-entry
STORAGE_VERSION = 1
STORAGE_KEY = DOMAIN

# Evento lanciato quando cambia la situazione "batterie scariche" (per il blueprint notifiche)
EVENT_SCARICHE = f"{DOMAIN}_scariche"

# ---- Chiavi entità (unique_id + translation_key) ----
KEY_LOW = "batterie_scariche"
KEY_PROBLEM = "problema_batterie"
KEY_THRESHOLD = "soglia_alert"
KEY_START = "orario_inizio_notifiche"
KEY_END = "orario_fine_notifiche"
KEY_NOTIFY_GOOGLE = "notifica_google"
KEY_NOTIFY_ALEXA = "notifica_alexa"
KEY_NOTIFY_PUSH = "notifica_push"
