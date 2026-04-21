from pathlib import Path

from flask import Flask, request, jsonify, send_from_directory
from model import calculate_score, get_model_metrics

FRONTEND_DIR = str(Path(__file__).resolve().parent.parent / "frontend")

app = Flask(__name__)


@app.after_request
def add_cors_headers(response):
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type"
    response.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
    return response


@app.route('/', methods=['GET'])
def home():
    return send_from_directory(FRONTEND_DIR, "index.html")


@app.route('/<path:path>', methods=['GET'])
def frontend_assets(path):
    return send_from_directory(FRONTEND_DIR, path)

@app.route('/score', methods=['POST'])
def score():
    data = request.json
    score, risk, risk_percent = calculate_score(data)
    return jsonify({"score": score, "risk": risk, "risk_percent": risk_percent})


@app.route('/score', methods=['OPTIONS'])
def score_options():
    return ("", 204)


@app.route('/metrics', methods=['GET'])
def metrics():
    return jsonify(get_model_metrics())


if __name__ == '__main__':
    app.run(debug=True, use_reloader=False)
