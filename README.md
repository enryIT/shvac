# SHVAC · Osservazione

Integrazione di sola lettura per Home Assistant. La dashboard mostra temperatura, obiettivo effettivo, domanda e fonte con riscontro per le sei stanze. Il dettaglio di ciascuna stanza mostra la freschezza dei segnali e lo storico degli ultimi 31 giorni.

| Impianto | Stanze |
| --- | --- |
| Solo idronico | Bagno |
| Dual | Cucina, Salotto |
| Trial | Studio, Camera, Disagio |

## Installazione

Configurazione verificata con Home Assistant 2026.12.0.

1. Copia `custom_components/shvac/` nella directory `custom_components/` di Home Assistant.
2. Copia `home_assistant/rooms.yaml` come `shvac_rooms.yaml` nella directory di configurazione. Sostituisci i selettori demo con le entità e gli attributi delle sei stanze.
3. Copia `home_assistant/dashboard.yaml` come `shvac_dashboard.yaml` e `home_assistant/custom_templates/shvac.jinja` nella directory `custom_templates/` di Home Assistant.
4. Integra queste chiavi nella configurazione esistente, mantenendo le impostazioni e i filtri già in uso.

```yaml
shvac: !include shvac_rooms.yaml

lovelace:
  dashboards:
    shvac-osservazione:
      mode: yaml
      title: Riscaldamento
      show_in_sidebar: true
      filename: shvac_dashboard.yaml

recorder:
  purge_keep_days: 32
```

Con eventuali filtri del Recorder, includi i sensori `sensor.shvac_*`. Se la configurazione usa già una conservazione più lunga, mantienila. Verifica la configurazione, riavvia Home Assistant e apri **Riscaldamento** dalla barra laterale. Lo storico si popola a partire dal primo dato raccolto. I collegamenti dal riepilogo aprono il dettaglio della stanza. La dashboard usa gli ID predefiniti dei sensori. Se li rinomini, aggiorna dashboard e template.

## Segnali

Ogni selettore legge lo stato di `entity` o il suo `attribute`. `temperature` e `target` sono obbligatori e accettano valori in °C. Usa il setpoint effettivo del termostato di stanza per `target`. Imposta `max_age` in secondi secondo la cadenza dell’entità. Il valore predefinito è 900 e l’integrazione verifica la scadenza ogni 5 secondi. La freschezza usa l’ultima pubblicazione a Home Assistant dell’entità selezionata. Un sensore che pubblica solo al cambio di valore può scadere durante un periodo stabile. Per attestare la freschezza di una misura stabile, scegli un segnale che la ripubblichi periodicamente.

| Segnale facoltativo | Valore atteso |
| --- | --- |
| `tpi` | Frazione da 0 a 1, valore con suffisso `%` o sensore con unità `%` (come quello di Versatile Thermostat). La dashboard mostra la percentuale. |
| `demand` | `on` o `off` dal regolatore di stanza. Entra in uso quando manca un TPI fresco. |
| `radiator_activity`, `split_activity` | Valore `hvac_action` riferito dal dispositivo. |
| `radiator_evidence`, `split_evidence` | `on` o `off` da un riscontro fisico di calore nella stanza. Usa un sensore binario o un attributo booleano. |

Configura il riscontro fisico a partire da segnali osservabili sull’impianto. Un solo riscontro positivo identifica la fonte confermata, due riscontri positivi indicano entrambe le fonti e due riscontri negativi indicano **Nessuna**. Con riscontri insufficienti la fonte resta **Sconosciuta**. Per il bagno conta solo il radiatore. Il dettaglio mostra domanda, attività riferita e riscontri separatamente.

## Verifica

Con Home Assistant installato nell’ambiente Python, esegui i test del motore dalla radice del repository.

```sh
python -m unittest discover -s tests -v
```

Per una prova su un’istanza locale usa la mappatura demo e pubblica stati simulati con l’[API degli stati di Home Assistant](https://developers.home-assistant.io/docs/api/rest/#post-apistatesentity_id). Ad esempio, pubblica `climate.demo_bagno` con stato `heat` e attributi `current_temperature: 19.5`, `temperature: 21`, `hvac_action: heating`, insieme a `sensor.demo_bagno_tpi` a `0.6` e `binary_sensor.demo_bagno_radiatore` a `on`. Nel dettaglio del Bagno compaiono 19,5 °C, 21 °C, TPI 60% e fonte Radiatore. Cambia la temperatura e ricarica lo storico dopo la scrittura del Recorder per vedere entrambi i campioni.
