from datetime import datetime, timezone

from flask import Flask, jsonify, request
from prometheus_client import CONTENT_TYPE_LATEST, Counter, generate_latest

app = Flask(__name__)

# Licznik prób - jedyna etykieta to wynik (2 wartości), nigdy fragment skrótu
ATTEMPTS = Counter("log_attempts", "Liczba zarejestrowanych prob sprawdzenia skrotu", ["found"])
# Oba szeregi istnieją od startu (z wartością 0), a nie dopiero po pierwszej próbie danego typu
ATTEMPTS.labels(found="true")
ATTEMPTS.labels(found="false")

@app.post("/log")
def log_attempt():
    data = request.get_json(silent=True) or {}
    # Tylko metadane próby - usługa log nie dostaje pełnego skrótu, hasła ani dostępu do bazy
    entry = {
        "time": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "hash_prefix": str(data.get("hash_prefix", ""))[:5],
        "found": bool(data.get("found")),
    }
    print(f"log: {entry}", flush=True)
    ATTEMPTS.labels(found="true" if entry["found"] else "false").inc()
    return jsonify({"status": "logged"}), 201

@app.get("/metrics")
def metrics():
    # Format tekstowy Prometheusa; Prometheus sam pobiera go co scrape_interval
    return generate_latest(), 200, {"Content-Type": CONTENT_TYPE_LATEST}

@app.get("/health")
def health():
    return jsonify({"status": "ok"})