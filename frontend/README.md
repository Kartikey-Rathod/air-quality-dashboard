# Air Quility Dashboard (Flask + Nuxt)

Questo progetto è una **dashboard full-stack per la qualità dell'aria** utilizzando un backend Flask/Python e un frontend Nuxt/Vue.  
Recupera i dati dalla [Zeroc Green API](https://api.zeroc.green/v1) e fornisce un'interfaccia semplice per esplorare le metriche delle varie stazioni.

---

## Funzionalità

- Elenco di tutte le stazioni disponibili con nome e indirizzo.
- Visualizzazione dei dettagli di una stazione selezionata.
- Visualizzazione delle metriche degli ultimi 10 giorni: min, media, max.
- Calcolo delle **medie ponderate** degli ultimi 7 giorni in base al `sample_size`.
- Grafico opzionale dei valori min, media e max degli ultimi 10 giorni.
- Gestione degli errori della API upstream in modo sicuro.
- CORS abilitato per integrazione con il frontend.

---

## Tecnologia utilizzata

- **Backend:** Python 3.x, Flask, Requests, Flask-CORS
- **Frontend:** Nuxt 3, Vue 3, Bootstrap 5
- **Opzionale:** Grafici a linee SVG per visualizzazione delle metriche

---

## Configurazione dell'API nel frontend

Il frontend Nuxt utilizza `runtimeConfig.public.apiBase` per puntare al backend Flask.  
Grazie al proxy configurato in `nuxt.config.ts`, le richieste a `/api` vengono automaticamente redirette al backend su `http://127.0.0.1:5000` durante lo sviluppo.

Esempio di chiamata dal frontend:

```js
const res = await $fetch(`${config.public.apiBase}/stations`);
```

---

## Installazione

1. **Clonare il repository:**

```bash
git clone <repository-url>
cd <repository-folder>
```

2. **Creare un ambiente virtuale Python**

```bash
   python -m venv venv
   source venv/bin/activate # Linux/macOS
   venv\Scripts\activate # Windows
```

3. **Installare le dipendenze del backend**

```bash
   pip install flask flask-cors requests
```

4. **Installare le dipendenze del frontend**

```bash
   cd frontend
   npm install
```

---

## Avvio dell'applicazione

1. **Backend (Flask)** (L'API sarà disponibile su: http://localhost:5000)

```bash
   python app.py
```

2. **Frontend (Nuxt)** (Il frontend sarà disponibile su: http://localhost:3000)

```bash
   npm run dev
```

---

## Endpoint API

1. **Lista stazioni**:
   GET /api/stations

**Risposta**:

```json
{
  "stations": [
    {
      "id": "uuid",
      "name": "Nome Stazione",
      "address": "Indirizzo Stazione",
      "site": "Sito Stazione",
      "grafana_id": 123
    }
  ]
}
```

2. **Dettagli stazione**:
   GET /api/stations/<station_id>
   **Risposta**:

```json
{
  "station": {
    "id": "uuid",
    "name": "Nome Stazione",
    "address": "Indirizzo Stazione",
    "site": "Sito Stazione",
    "grafana_id": 123
  },
  "metrics": [
    {
      "name": "Nome Metrica",
      "data_points": [
        { "min": 10, "average": 12, "max": 15, "sample_size": 5 },
        ...
      ]
    }
  ],
  "_weighted_averages_last7": {
    "Nome Metrica": 12.3
  }
}
```

---

## NOTE

**Le medie ponderate sono calcolate usando la formula:**
media_ponderata = somma(average \* sample_size) / somma(sample_size)

- Vengono considerati solo gli ultimi 7 giorni con sample_size > 0.
- Il frontend mostra le metriche in tabella e opzionalmente in un grafico lineare degli ultimi 10 giorni.
- Sono inclusi meccanismi di gestione degli errori: se la API upstream non risponde, gli endpoint restituiscono array vuoti o messaggi di errore descrittivi.

---

## Licenza

MIT License
