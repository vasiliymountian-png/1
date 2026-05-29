from flask import Flask, request, jsonify
import requests

app = Flask(__name__)

WB_BASES = {
    "analytics": "https://seller-analytics-api.wildberries.ru",
    "statistics": "https://statistics-api.wildberries.ru",
    "content":    "https://suppliers-api.wildberries.ru",
}

@app.route("/proxy/<api>/<path:path>", methods=["GET", "POST"])
def proxy(api, path):
    base = WB_BASES.get(api)
    if not base:
        return jsonify({"error": f"Unknown api '{api}'. Use: {list(WB_BASES.keys())}"}), 400

    token = request.headers.get("Authorization")
    if not token:
        return jsonify({"error": "Missing Authorization header"}), 401

    url = f"{base}/{path}"
    headers = {
        "Authorization": token,
        "Content-Type": "application/json",
    }

    if request.method == "POST":
        resp = requests.post(url, headers=headers, json=request.get_json(), params=request.args)
    else:
        resp = requests.get(url, headers=headers, params=request.args)

    try:
        return jsonify(resp.json()), resp.status_code
    except Exception:
        return resp.text, resp.status_code


@app.route("/health")
def health():
    return jsonify({"status": "ok"})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
