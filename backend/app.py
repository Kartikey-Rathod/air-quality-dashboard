from flask import Flask, jsonify #importa le classi Flask per creare applicazioni web e jsonify per convertire i dati in formato JSON
from flask_cors import CORS # importa CORS per gestire le richieste cross-origin da parte del browser
import requests # importa la libreria requests per effettuare richieste HTTP

app = Flask(__name__) # Crea un'istanza dell'applicazione Flask
CORS(app)  # Abilita CORS per l'applicazione Flask

# ==========================
# BASIC CONFIGURATION
# ==========================
UPSTREAM_BASE = 'https://api.zeroc.green/v1'  # Base URL della Zeroc API da cui prendere i dati
TIMEOUT = 10  # Seconds for upstream API requests

# ==========================
# FUNCTION TO COMPUTE WEIGHTED AVERAGES
# ==========================
def compute_weighted_averages(metrics): # Funzione per calcolare le medie ponderate che riceve una lista di metriche
    """
    Calculate the weighted average of metrics based on sample_size
    considering the last 7 days of data points.
    """
    if not metrics:
        return {}

    results = {}
    for m in metrics: #Per ogni metrica (es: NO₂, CO₂, PM10, ecc.)
        name = m.get("name")
        points = m.get("data_points", [])[-7:]  # Take the last 7 days
        total_weight, total_value = 0, 0 # Inizializza il peso totale e il valore totale a zero
        for p in points: #Per ogni giorno estraiamo
            avg = p.get("average") # la media giornaliera
            w = p.get("sample_size", 0) #il numero di campioni raccolti quel giorno
            if avg is not None and w > 0: #Ignora valori nulli o campioni zero
                total_value = total_value + (avg * w) # Aggiorna il valore totale moltiplicando la media per il peso
                total_weight = total_value + w # Aggiorna il peso totale
        results[name] = round(total_value / total_weight, 2) if total_weight else None # Calcola la media ponderata e arrotonda a 2 decimali
    return results

# ==========================
# ENDPOINT: GET ALL STATIONS
# ==========================
@app.route('/api/stations', methods=['GET']) # Definisce un endpoint API per ottenere tutte le stazioni
def api_stations():
    """
    Returns the list of all stations with their UUIDs.
    """
    url = f"{UPSTREAM_BASE}/stations/" # Costruisce l'URL per ottenere tutte le stazioni
    try:
        r = requests.get(url, timeout=TIMEOUT, verify=True) # Effettua una richiesta GET all'API Zeroc con un timeout di 10 secondi
        r.raise_for_status() # Controlla se la richiesta ha avuto successo
        data = r.json().get("stations", [])  # Estrae la lista delle stazioni dalla risposta JSON
        print(f"Zeroc API response OK ({len(data)} stations)") #log di debug
    except requests.RequestException as e: # Gestisce eventuali errori di richiesta
        print("Zeroc API error:", e)
        # Return empty list if upstream API fails
        data = []

    return jsonify({"stations": data}) # Restituisce la lista delle stazioni in formato JSON

# ==========================
# ENDPOINT: GET STATION DETAILS
# ==========================
@app.route('/api/stations/<station_id>', methods=['GET']) # Definisce un endpoint API per ottenere i dettagli di una stazione specifica
def station_detail(station_id):
    """
    Returns details for a specific station by UUID.
    """
    url = f"{UPSTREAM_BASE}/stations/{station_id}" # Costruisce l'URL per ottenere i dettagli della stazione specifica
    try:
        r = requests.get(url, timeout=TIMEOUT, verify=True) 
        r.raise_for_status() # Controlla se la richiesta ha avuto successo
        data = r.json() # Estrae i dati JSON dalla risposta
    except requests.HTTPError as http_err: # Gestisce eventuali errori HTTP
        print(f"HTTP error for {station_id}: {http_err}")
        return jsonify({"error": "upstream_error", "message": str(http_err)}), 502 # Restituisce un errore 502 Bad Gateway se la richiesta fallisce
    except requests.RequestException as req_err: # Gestisce altri errori di richiesta
        print(f"Request error for {station_id}: {req_err}") 
        return jsonify({"error": "upstream_error", "message": str(req_err)}), 502 # Restituisce un errore 502 Bad Gateway se la richiesta fallisce

    # Extract metrics from response and compute weighted averages
    metrics_root = data.get("metrics", []) # Estrae le metriche dalla risposta JSON
    weighted = compute_weighted_averages(metrics_root) # Calcola le medie ponderate delle metriche

    # Build JSON response
    return jsonify({ # Restituisce un oggetto che contiene i dettagli della stazione, le metriche e le medie ponderate
        "station": {
            "id": data.get("id"), 
            "name": data.get("name"),
            "address": data.get("address"),
            "site": data.get("site"),
            "grafana_id": data.get("grafana_id")
        },
        "metrics": metrics_root,
        "_weighted_averages_last7": weighted
    }), 200

# ==========================
# RUN SERVER
# ==========================
if __name__ == '__main__': # Avvia l'applicazione Flask se il file viene eseguito direttamente
    port = 5000 # Porta su cui eseguire il server Flask
    app.run(host='0.0.0.0', port=port, debug=True) # Esegue l'applicazione Flask in modalità debug, accessibile da tutte le interfacce di rete
