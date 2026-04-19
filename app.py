from flask import Flask, request, jsonify, abort
from elasticsearch import Elasticsearch, NotFoundError
from elasticsearch.helpers import scan
import os

app = Flask(__name__)

ES_HOST = os.getenv("ES_HOST", "http://localhost:9200")
ES_INDEX = "service_status"

es = Elasticsearch(ES_HOST)


def ensure_index():
    if not es.indices.exists(index=ES_INDEX):
        es.indices.create(
            index=ES_INDEX,
            body={
                "mappings": {
                    "properties": {
                        "service_name":   {"type": "keyword"},
                        "service_status": {"type": "keyword"},
                        "host_name":      {"type": "keyword"},
                    }
                }
            },
        )


@app.before_request
def setup():
    ensure_index()


# ---------------------------------------------------------------------------
# POST /add
# ---------------------------------------------------------------------------
@app.route("/add", methods=["POST"])
def add():
    payload = request.get_json(silent=True)
    if not payload:
        abort(400, description="Request body must be valid JSON.")

    required = {"service_name", "service_status", "host_name"}
    missing = required - payload.keys()
    if missing:
        abort(400, description=f"Missing fields: {', '.join(missing)}")

    doc = {
        "service_name":   payload["service_name"],
        "service_status": payload["service_status"].upper(),
        "host_name":      payload["host_name"],
    }

    resp = es.index(index=ES_INDEX, document=doc)
    return jsonify({"result": resp["result"], "id": resp["_id"]}), 201


# ---------------------------------------------------------------------------
# GET /healthcheck  — all services (latest status per service)
# ---------------------------------------------------------------------------
@app.route("/healthcheck", methods=["GET"])
def healthcheck_all():
    query = {
        "size": 0,
        "aggs": {
            "by_service": {
                "terms": {"field": "service_name", "size": 100},
                "aggs": {
                    "latest": {
                        "top_hits": {
                            "size": 1,
                            "_source": ["service_name", "service_status", "host_name"],
                        }
                    }
                },
            }
        },
    }

    resp = es.search(index=ES_INDEX, body=query)
    buckets = resp["aggregations"]["by_service"]["buckets"]

    results = [
        bucket["latest"]["hits"]["hits"][0]["_source"]
        for bucket in buckets
    ]

    if not results:
        return jsonify({"message": "No data found."}), 404

    return jsonify(results), 200


# ---------------------------------------------------------------------------
# GET /healthcheck/<serviceName>  — latest status for one service
# ---------------------------------------------------------------------------
@app.route("/healthcheck/<string:service_name>", methods=["GET"])
def healthcheck_service(service_name):
    query = {
        "size": 1,
        "query": {"term": {"service_name": service_name}},
    }

    try:
        resp = es.search(index=ES_INDEX, body=query)
        hits = resp["hits"]["hits"]
        if not hits:
            abort(404, description=f"No data found for service '{service_name}'.")
        return jsonify(hits[0]["_source"]), 200
    except NotFoundError:
        abort(404, description=f"Service '{service_name}' not found.")


# ---------------------------------------------------------------------------
# Error handlers
# ---------------------------------------------------------------------------
@app.errorhandler(400)
def bad_request(e):
    return jsonify({"error": str(e.description)}), 400


@app.errorhandler(404)
def not_found(e):
    return jsonify({"error": str(e.description)}), 404


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=6000, debug=True)
