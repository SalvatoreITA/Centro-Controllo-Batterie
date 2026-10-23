<p align="center">
  <img src="brand/icon.png" width="120" alt="Centro Controllo Batterie">
</p>

<h1 align="center">🔋 Centro Controllo Batterie</h1>

<p align="center">
  <b>Custom component per Home Assistant — monitoraggio batterie con avvisi vocali e push</b><br>
  <sub>by <a href="https://www.domhouse.it">DomHouse.it</a></sub>
</p>

<p align="center">
  <a href="https://github.com/hacs/integration"><img src="https://img.shields.io/badge/HACS-Custom-41BDF5.svg" alt="HACS Custom"></a>
  <img src="https://img.shields.io/badge/version-1.3.3-blue.svg" alt="Versione">
  <img src="https://img.shields.io/badge/Home%20Assistant-2024.11%2B-41BDF5.svg" alt="HA 2024.11+">
  <img src="https://img.shields.io/badge/license-MIT-green.svg" alt="MIT">
</p>

---

## 📖 Cos'è

**Centro Controllo Batterie** tiene d'occhio i sensori di batteria dei tuoi
dispositivi (sensori Zigbee, telecomandi, serrature, valvole…) e ti **avvisa
quando una o più scendono sotto una soglia** che decidi tu — via **voce**
(Google / Alexa) e **push** sul telefono.

È l'evoluzione in custom component del package YAML DomHouse: stessa logica, ma
installabile da HACS, **configurabile al 100% dall'interfaccia** e senza scrivere
una riga di YAML.

> 💡 Si abbina alla card Lovelace **[DomHouse Battery Card](https://github.com/SalvatoreITA/domhouse-battery-card)**,
> che si auto-configura dal dispositivo e mostra tutte le batterie a colpo d'occhio.

---

## ✨ Caratteristiche

- 🔌 **Configurazione da UI**: scegli il nome e i sensori batteria, fine.
- 📊 **Entità pronte all'uso**: sensore batterie scariche, "problema batterie", soglia regolabile, orari e interruttori notifiche.
- 🗣️ **Avvisi vocali** su Google e Alexa + 📱 **notifica push**, con **fascia oraria** per non disturbare di notte.
- 🎛️ **Tutto regolabile a runtime** dalle entità (soglia, orari, canali on/off) e **persistente** tra i riavvii.
- 🧩 **Un solo blueprint** per le notifiche: la logica sta nell'integrazione, tu indichi solo i dispositivi di destinazione.
- 🏷️ Usa il **Nome** che hai dato all'entità (non il nome col prefisso di stanza/device).
- 🧪 **Nessun cloud**: tutto in locale.

---

## ✅ Requisiti

- Home Assistant **2024.11** o successivo.
- Uno o più sensori con la percentuale di batteria (stato numerico 0–100).
- *(Opzionali, per le notifiche)*: Google con TTS, [Alexa Media Player](https://github.com/alandtse/alexa_media_player), app Home Assistant per il push.

---

## 📦 Installazione

### Opzione A — HACS (consigliata)

1. In HACS apri il menu **⋮ → Repository personalizzate**.
2. Incolla `https://github.com/SalvatoreITA/ha-centro-controllo-batterie`, categoria **Integration**, poi **Aggiungi**.
3. Cerca **Centro Controllo Batterie**, installalo e **riavvia** Home Assistant.

[![Apri in HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=SalvatoreITA&repository=ha-centro-controllo-batterie&category=integration)

### Opzione B — Manuale

1. Copia la cartella `custom_components/centro_controllo_batterie/` dentro `config/custom_components/`.
2. *(Per le notifiche)* copia il blueprint `blueprints/automation/domhouse/centro_controllo_batterie.yaml` in `config/blueprints/automation/`.
3. Riavvia Home Assistant.

---

## ⚙️ Configurazione

**Impostazioni → Dispositivi e servizi → Aggiungi integrazione → "Centro Controllo Batterie"**

[![Aggiungi integrazione](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=centro_controllo_batterie)

Ti vengono chiesti solo due campi:

| Campo | Obbligatorio | Descrizione |
|---|:---:|---|
| **Nome** | ✅ | Nome del dispositivo (es. "Centro Controllo Batterie", oppure "Batterie Casa", "Batterie Ufficio"…). |
| **Sensori batteria da monitorare** | ✅ | Seleziona i sensori con la percentuale di batteria. |

Soglia e orari **non** si impostano qui: nascono come **entità** con i valori di
default (soglia 20%, orari 09:00–21:00) e li regoli dopo, dalla card o dalla
pagina del dispositivo.

Per cambiare in seguito la **lista dei sensori** usa **Configura** sull'integrazione.
Puoi aggiungere l'integrazione **più volte** (una istanza per gruppo di batterie).

---

## 🧩 Entità create

Gli `entity_id` dipendono dal **Nome** del dispositivo (qui l'esempio con "Centro Controllo Batterie").

| Entità | Tipo | A cosa serve |
|---|---|---|
| `sensor.…_batterie_scariche` | Sensore | **Stato = numero** di batterie scariche. Attributi utili per card/automazioni (vedi sotto). |
| `binary_sensor.…_problema_batterie` | Binary sensor `battery` | **ON** se almeno una batteria è scarica (ottimo per badge/avvisi). |
| `number.…_soglia_alert_batteria` | Number (slider 1–100%) | **Soglia**: una batteria è "scarica" se ≤ a questo valore. |
| `time.…_orario_inizio_notifiche` | Time | Inizio **finestra oraria** degli avvisi vocali. |
| `time.…_orario_fine_notifiche` | Time | Fine finestra oraria degli avvisi vocali. |
| `switch.…_notifica_google` | Switch | Abilita/disabilita il canale **Google**. |
| `switch.…_notifica_alexa` | Switch | Abilita/disabilita il canale **Alexa**. |
| `switch.…_notifica_push` | Switch | Abilita/disabilita il canale **Push**. |

### Attributi del sensore `batterie_scariche`

| Attributo | Esempio | Descrizione |
|---|---|---|
| `batterie` | `Bagno 8%, Studio 15%` | Elenco scariche, pronto da leggere nelle notifiche. |
| `lista` | `["Bagno 8%", "Studio 15%"]` | Le stesse, come lista. |
| `entita` | `["sensor.batteria_bagno", …]` | Gli `entity_id` delle scariche. |
| `conteggio` | `2` | Numero di scariche (= stato). |
| `soglia` | `20` | Soglia attuale. |
| `batterie_tutte` | `[{name, level, entity_id}, …]` | **Tutte** le batterie monitorate con il livello (lo usa la card). |

> 🏷️ Per il nome di ogni batteria viene usato il **Nome impostato sull'entità**
> (campo *Nome* nelle impostazioni dell'entità). Se non l'hai personalizzato, si
> usa il nome completo (friendly name).

---

## 🔔 Notifiche (blueprint)

La **logica** (quali canali sono attivi e la fascia oraria) è dentro
l'integrazione: quando l'elenco delle batterie scariche cambia, viene lanciato
un **evento** già con i flag calcolati. Il blueprint ascolta solo quell'evento,
quindi ti chiede **soltanto i dispositivi di destinazione**.

### 1. Importa il blueprint

[![Importa blueprint](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2FSalvatoreITA%2Fha-centro-controllo-batterie%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fdomhouse%2Fcentro_controllo_batterie.yaml)

### 2. Crea l'automazione e compila solo le destinazioni

| Sezione | Campo | Note |
|---|---|---|
| **Google** | Media player + **Servizio TTS** | Dispositivi su cui annunciare. Servizio TTS modificabile (default `tts.google_translate_say`). |
| **Alexa** | Media player | Richiede *Alexa Media Player*. |
| **Push** | **Servizio notifica** | Metti il tuo `notify.mobile_app_…` e basta: titolo e testo li compone il blueprint. |
| **Messaggi** | Testi | Testo vocale, titolo e testo push (hanno già un default sensato). |

Lascia **vuoti i canali che non usi**.

### Come decide quando/che cosa inviare

- Una batteria è **scarica** quando `livello ≤ soglia` (entità `number`).
- L'evento parte **quando cambia l'elenco** delle scariche (una nuova batteria che scende, o una che rientra con altre ancora giù) — **non** a ogni −1%, così niente notifiche a raffica.
- **Google / Alexa**: inviano solo se il rispettivo switch è ON **e** si è dentro la fascia oraria.
- **Push**: invia se lo switch Push è ON, **ignora** la fascia oraria (come nel package originale).

---

## 🛠️ Evento (per automazioni personalizzate)

Se vuoi scriverti un'automazione tua invece del blueprint, ascolta questo evento:

**`centro_controllo_batterie_scariche`**

```yaml
# Esempio di dati dell'evento
entry_id: "a1b2c3…"        # istanza dell'integrazione
name: "Centro Controllo Batterie"
message: "Bagno 8%, Studio 15%"
count: 2
lista: ["Bagno 8%", "Studio 15%"]
google: true               # switch Google ON e dentro la fascia oraria
alexa: false               # switch Alexa OFF oppure fuori fascia
push: true                 # switch Push ON (la fascia non conta)
```

---

## 🖥️ Card Lovelace

Per una visualizzazione completa usa la card ufficiale:
**[DomHouse Battery Card](https://github.com/SalvatoreITA/domhouse-battery-card)** —
si auto-configura scegliendo il dispositivo, mostra tutte le batterie con barre
colorate, la soglia (slider), gli interruttori notifiche e la finestra oraria.

In alternativa puoi mettere le entità in una semplice card `entities`:

```yaml
type: entities
title: Centro Controllo Batterie
entities:
  - sensor.centro_controllo_batterie_batterie_scariche
  - binary_sensor.centro_controllo_batterie_problema_batterie
  - number.centro_controllo_batterie_soglia_alert_batteria
  - time.centro_controllo_batterie_orario_inizio_notifiche
  - time.centro_controllo_batterie_orario_fine_notifiche
  - switch.centro_controllo_batterie_notifica_google
  - switch.centro_controllo_batterie_notifica_alexa
  - switch.centro_controllo_batterie_notifica_push
```

---

## ❓ FAQ

<details>
<summary><b>Se un sensore non esiste più in Home Assistant, viene cancellato dalla configurazione?</b></summary>

No. L'`entity_id` resta salvato nella configurazione (è una tua scelta). Quel
sensore viene trattato come "senza dato": compare come **—** e **non** viene
contato tra le scariche, senza errori. Per toglierlo davvero vai su **Configura**
e deselezionalo dalla lista.
</details>

<details>
<summary><b>Posso monitorare gruppi diversi separatamente?</b></summary>

Sì: aggiungi l'integrazione più volte. Ogni istanza è un dispositivo a sé con le
sue entità (es. "Batterie Casa" e "Batterie Ufficio").
</details>

<details>
<summary><b>Posso usare un motore TTS diverso da Google Translate?</b></summary>

Sì: nel blueprint il **Servizio TTS** è un campo modificabile (es. `tts.cloud_say`,
`tts.google_cloud_say`, ecc.).
</details>

<details>
<summary><b>Serve per forza il blueprint?</b></summary>

No. Puoi usare `sensor`/`binary_sensor` nelle tue automazioni, oppure ascoltare
direttamente l'evento `centro_controllo_batterie_scariche`.
</details>

<details>
<summary><b>I valori di soglia/orari/switch si perdono al riavvio?</b></summary>

No: vengono salvati e ripristinati automaticamente dall'integrazione.
</details>

---

## 🔁 Migrazione dal package YAML

1. Installa l'integrazione e seleziona gli stessi sensori batteria.
2. Importa il blueprint e crea l'automazione notifiche (Google / Alexa / Push).
3. Verifica che funzioni, poi rimuovi dal vecchio package i blocchi `template`,
   `input_number`, `input_datetime`, `input_boolean`, `group`, `notify` e la
   relativa automazione.

| Package YAML | Integrazione |
|---|---|
| `sensor.batterie_scariche` (stringa) | `sensor.…_batterie_scariche` (conteggio) + attributo `batterie` |
| `input_number.soglia_alert_batteria` | `number.…_soglia_alert_batteria` |
| `input_datetime.orario_inizio/fine_notifiche_batterie` | `time.…_orario_inizio/fine_notifiche` |
| `input_boolean.notify_google/alexa/push_batterie` | `switch.…_notifica_google/alexa/push` |
| automazione + `notify` group | evento `centro_controllo_batterie_scariche` + blueprint |

---

## 🐞 Problemi

Se qualcosa non carica o le notifiche non partono:

1. **Impostazioni → Sistema → Log**: cerca righe con `centro_controllo_batterie`.
2. **Strumenti per sviluppatori → Eventi**: ascolta `centro_controllo_batterie_scariche` e fai scendere una batteria sotto soglia per vedere i flag.
3. Apri una [Issue](https://github.com/SalvatoreITA/ha-centro-controllo-batterie/issues) allegando il log.

---

## 🤝 Contribuire

Richieste di funzionalità e segnalazioni bug nelle
[Issues](https://github.com/SalvatoreITA/ha-centro-controllo-batterie/issues).
Le PR sono benvenute.

## 📄 Licenza

Rilasciato sotto licenza **MIT** — vedi [LICENSE](LICENSE).

<p align="center"><sub>Progetto <b>DomHouse.it</b> · Salvatore Lentini</sub></p>
