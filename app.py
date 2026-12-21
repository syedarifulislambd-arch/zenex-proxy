from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
import os
import time

app = Flask(__name__)
CORS(app)

ZENEX_BASE = "https://api.zenexnetwork.com"
ZENEX_KEY = os.environ.get("ZENEX_API_KEY", "YOUR_API_KEY_HERE")

HEADERS = {
    "mapikey": ZENEX_KEY,
    "Content-Type": "application/json",
    "Accept": "application/json"
}

_ranges_cache = {"ts": 0, "data": None}
RANGES_TTL = 120


@app.route("/api/ranges", methods=["GET"])
def ranges():
    now = time.time()
    if _ranges_cache["data"] and (now - _ranges_cache["ts"] < RANGES_TTL):
        return jsonify(_ranges_cache["data"])
    try:
        r = requests.get(f"{ZENEX_BASE}/v1/active-ranges", headers=HEADERS, timeout=15)
        data = r.json()
        _ranges_cache["ts"] = now
        _ranges_cache["data"] = data
        return jsonify(data)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/getnum", methods=["POST"])
def getnum():
    body = request.get_json() or {}
    range_val = body.get("range")
    if not range_val:
        return jsonify({"error": "range required"}), 400
    payload = {
        "range": range_val,
        "is_national": bool(body.get("is_national", False)),
        "remove_plus": bool(body.get("remove_plus", False))
    }
    try:
        r = requests.post(f"{ZENEX_BASE}/v1/getnum", headers=HEADERS, json=payload, timeout=20)
        return jsonify(r.json()), r.status_code
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/sms", methods=["GET"])
def sms():
    try:
        r = requests.get(f"{ZENEX_BASE}/v1/numsuccess/info", headers=HEADERS, timeout=15)
        return jsonify(r.json()), r.status_code
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
