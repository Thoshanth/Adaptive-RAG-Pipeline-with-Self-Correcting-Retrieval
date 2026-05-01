"""Prometheus metrics for observability."""

from prometheus_client import Counter, Histogram, Gauge, generate_latest


# Counters
query_total = Counter(
    "rag_queries_total", 
    "Total queries processed"
)

rewrite_total = Counter(
    "rag_rewrites_total", 
    "Total query rewrites triggered"
)

hallucination_total = Counter(
    "rag_hallucinations_total", 
    "Total hallucination flags raised"
)

# Histograms
latency_histogram = Histogram(
    "rag_query_latency_ms",
    "Query latency in milliseconds",
    buckets=[100, 250, 500, 1000, 2000, 5000, 10000],
)

confidence_histogram = Histogram(
    "rag_retrieval_confidence",
    "Retrieval confidence scores",
    buckets=[0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0],
    labelnames=["attempt"],
)

# Gauges
active_queries = Gauge(
    "rag_active_queries", 
    "Currently processing queries"
)


class RAGMetrics:
    """
    Metrics collector for RAG pipeline.
    """
    
    def record_latency(self, ms: float):
        """Record query latency."""
        latency_histogram.observe(ms)
        query_total.inc()
    
    def record_retrieval_confidence(self, confidence: float, attempt: int):
        """Record retrieval confidence score."""
        confidence_histogram.labels(attempt=str(attempt)).observe(confidence)
    
    def increment_rewrite_count(self):
        """Increment query rewrite counter."""
        rewrite_total.inc()
    
    def flag_hallucination(self):
        """Increment hallucination counter."""
        hallucination_total.inc()


def get_metrics_response():
    """
    Get Prometheus metrics in text format.
    
    Returns:
        Metrics string in Prometheus format
    """
    return generate_latest().decode("utf-8")
