from flask import Flask, jsonify
from flask_cors import CORS
import requests

app = Flask(__name__)
CORS(app)  # Enable CORS to allow cross-origin requests

# ==========================
# BASIC CONFIGURATION
# ==========================
UPSTREAM_BASE = 'https://api.zeroc.green/v1'  # Real Zeroc API base URL
TIMEOUT = 10  # Seconds for upstream API requests

# ==========================
# FUNCTION TO COMPUTE WEIGHTED AVERAGES
# ==========================
def compute_weighted_averages(metrics):
    """
    Calculate the weighted average of metrics based on sample_size
    considering the last 7 days of data points.
    """
    if not metrics:
        return {}

    results = {}
    for m in metrics:
        name = m.get("name")
        points = m.get("data_points", [])[-7:]  # Take the last 7 days
        total_weight, total_value = 0, 0
        for p in points:
            avg = p.get("average")
            w = p.get("sample_size", 0)
            if avg is not None and w > 0:
                total_value += avg * w
                total_weight += w
        results[name] = round(total_value / total_weight, 2) if total_weight else None
    return results

# ==========================
# ENDPOINT: GET ALL STATIONS
# ==========================
@app.route('/api/stations', methods=['GET'])
def api_stations():
    """
    Returns the list of all stations with their UUIDs.
    """
    url = f"{UPSTREAM_BASE}/stations/"
    try:
        r = requests.get(url, timeout=TIMEOUT, verify=True)
        r.raise_for_status()
        data = r.json().get("stations", [])  # The real response contains "stations"
        print(f"Zeroc API response OK ({len(data)} stations)")
    except requests.RequestException as e:
        print("Zeroc API error:", e)
        # Return empty list if upstream API fails
        data = []

    return jsonify({"stations": data})

# ==========================
# ENDPOINT: GET STATION DETAILS
# ==========================
@app.route('/api/stations/<station_id>', methods=['GET'])
def station_detail(station_id):
    """
    Returns details for a specific station by UUID.
    """
    url = f"{UPSTREAM_BASE}/stations/{station_id}"
    try:
        r = requests.get(url, timeout=TIMEOUT, verify=True)
        r.raise_for_status()
        data = r.json()
    except requests.HTTPError as http_err:
        print(f"HTTP error for {station_id}: {http_err}")
        return jsonify({"error": "upstream_error", "message": str(http_err)}), 502
    except requests.RequestException as req_err:
        print(f"Request error for {station_id}: {req_err}")
        return jsonify({"error": "upstream_error", "message": str(req_err)}), 502

    # Extract metrics from response and compute weighted averages
    metrics_root = data.get("metrics", [])
    weighted = compute_weighted_averages(metrics_root)

    # Build JSON response
    return jsonify({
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
if __name__ == '__main__':
    port = 5000
    app.run(host='0.0.0.0', port=port, debug=True)
