from flask import Flask, request
from prometheus_client import (
    Counter,
    Histogram,
    Gauge,
    generate_latest,
    CONTENT_TYPE_LATEST,
)
import time
import random

app = Flask(__name__)

# --- Prometheus Metrics ---
REQUEST_COUNT = Counter(
    "http_requests_total",
    "Total HTTP requests",
    ["method", "endpoint", "status"],
)

REQUEST_DURATION = Histogram(
    "http_request_duration_seconds",
    "HTTP request duration in seconds",
    ["method", "endpoint"],
    buckets=[0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0, 10.0],
)

IN_PROGRESS = Gauge(
    "http_requests_in_progress",
    "Number of HTTP requests in progress",
    ["method", "endpoint"],
)


def track_request(endpoint):
    """Decorator to track request metrics."""
    def decorator(f):
        def wrapper(*args, **kwargs):
            method = request.method
            IN_PROGRESS.labels(method=method, endpoint=endpoint).inc()
            start_time = time.time()
            try:
                response = f(*args, **kwargs)
                status = response[1] if isinstance(response, tuple) else 200
                REQUEST_COUNT.labels(
                    method=method, endpoint=endpoint, status=status
                ).inc()
                return response
            except Exception:
                REQUEST_COUNT.labels(
                    method=method, endpoint=endpoint, status=500
                ).inc()
                return {"error": "Internal Server Error"}, 500
            finally:
                duration = time.time() - start_time
                REQUEST_DURATION.labels(
                    method=method, endpoint=endpoint
                ).observe(duration)
                IN_PROGRESS.labels(method=method, endpoint=endpoint).dec()
        wrapper.__name__ = f.__name__
        return wrapper
    return decorator


@app.route("/")
@track_request("/")
def index():
    return {"message": "Welcome to the Sample Monitoring App!", "status": "healthy"}


@app.route("/api/data")
@track_request("/api/data")
def get_data():
    # Simulate variable response time
    time.sleep(random.uniform(0.01, 0.3))
    return {
        "data": [
            {"id": 1, "name": "Item 1"},
            {"id": 2, "name": "Item 2"},
            {"id": 3, "name": "Item 3"},
        ]
    }


@app.route("/api/slow")
@track_request("/api/slow")
def slow_endpoint():
    # Simulate slow response
    time.sleep(random.uniform(0.5, 2.0))
    return {"message": "Slow response completed"}


@app.route("/api/error")
@track_request("/api/error")
def error_endpoint():
    # Simulate occasional errors
    if random.random() < 0.3:
        return {"error": "Something went wrong"}, 500
    return {"message": "Success"}


@app.route("/health")
def health():
    return {"status": "healthy"}


@app.route("/metrics")
def metrics():
    return generate_latest(), 200, {"Content-Type": CONTENT_TYPE_LATEST}


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
