from flask import Flask, jsonify, request
from pymongo import MongoClient
import os

app = Flask(__name__)

MONGO_URI = os.environ.get("MONGO_URI", "mongodb://mongo:27017/")
DB_NAME = os.environ.get("DB_NAME", "appdb")

client = MongoClient(MONGO_URI)
db = client[DB_NAME]
collection = db["items"]


@app.route("/", methods=["GET"])
def index():
    return jsonify({"status": "ok", "message": "Flask API is running"})


@app.route("/health", methods=["GET"])
def health():
    try:
        client.admin.command("ping")
        return jsonify({"status": "healthy", "db": "connected"})
    except Exception as e:
        return jsonify({"status": "unhealthy", "db": str(e)}), 500


@app.route("/items", methods=["GET"])
def get_items():
    items = list(collection.find({}, {"_id": 0}))
    return jsonify(items)


@app.route("/items", methods=["POST"])
def create_item():
    data = request.get_json()
    if not data or "name" not in data:
        return jsonify({"error": "Field 'name' is required"}), 400
    collection.insert_one(data)
    return jsonify({"message": "Item created", "item": data}), 201


@app.route("/items/<name>", methods=["DELETE"])
def delete_item(name):
    result = collection.delete_one({"name": name})
    if result.deleted_count == 0:
        return jsonify({"error": "Item not found"}), 404
    return jsonify({"message": f"Item '{name}' deleted"})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
