from prometheus_client import Counter, Histogram


REQUESTS = Counter(
    "solari_http_requests_total",
    "HTTP requests",
    ["method", "path", "status"],
)
REQUEST_LATENCY = Histogram(
    "solari_http_request_duration_seconds",
    "HTTP request duration",
    ["method", "path"],
)
SEARCHES = Counter(
    "solari_searches_total",
    "Similarity searches",
    ["status"],
)
INGESTION_RECORDS = Counter(
    "solari_ingestion_records_total",
    "Ingestion records",
    ["status"],
)
