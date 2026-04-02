from flask import Flask, jsonify
import os

app = Flask(__name__)

@app.route("/")
def home():
    return jsonify({"message": "UrbanHub API", "status": "ok"})

@app.route("/health")
def health():
    return jsonify({"service": "up"}), 200

@app.route("/config")
def config():
    env = os.getenv("APP_ENV", "dev")
    return jsonify({"environment": env})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
