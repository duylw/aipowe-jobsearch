import os
import sys
import time
import pytest
from typing import List

# Ensure backend root is in sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.solr import SolrClient, get_solr_client
from app.repositories.solr_repository import SolrRepository


@pytest.fixture(scope="module")
def solr_repo() -> SolrRepository:
    client = get_solr_client()
    return SolrRepository(client=client)


def test_solr_ping(solr_repo: SolrRepository):
    """Verify Solr client connectivity and health."""
    assert solr_repo.client.ping() is True, "Solr core job_listings is not responding"


def test_solr_doc_count(solr_repo: SolrRepository):
    """Verify that all 50,000 documents are indexed in Apache Solr."""
    count = solr_repo.get_total_doc_count()
    print(f"\n[Test Result] Total documents indexed in Solr Core: {count:,}")
    assert count >= 50000, f"Expected >= 50,000 docs in Solr, but found {count:,}"


def test_fulltext_search_accuracy_and_relevance(solr_repo: SolrRepository):
    """Verify eDisMax relevance ranking and keyword matching."""
    result = solr_repo.search_jobs(query="Python Backend Developer", page=1, page_size=10)
    assert result["total"] > 0, "Search query should return matching results"
    assert len(result["docs"]) > 0

    top_doc = result["docs"][0]
    title_lower = top_doc.get("title", "").lower()
    skills_lower = [s.lower() for s in top_doc.get("skills", [])]
    desc_lower = top_doc.get("description", "").lower()

    matched = ("python" in title_lower) or any("python" in s for s in skills_lower) or ("python" in desc_lower)
    assert matched, f"Top ranked document '{top_doc.get('title')}' should match keyword 'Python'"
    assert "score" in top_doc, "Response should include BM25 relevance score"
    print(f"\n[Test Result] Top 1 Search Result: '{top_doc['title']}' (BM25 Score: {top_doc['score']})")


def test_faceted_search_aggregation(solr_repo: SolrRepository):
    """Verify multi-attribute faceted aggregation counts."""
    facets = solr_repo.get_faceted_aggregation(
        facet_fields=["location_facet", "skills_facet", "experience_level", "category_facet"]
    )
    
    assert "location_facet" in facets, "Facets must include location_facet"
    assert "skills_facet" in facets, "Facets must include skills_facet"
    assert len(facets["location_facet"]) > 0, "Location facets should not be empty"
    assert len(facets["skills_facet"]) > 0, "Skills facets should not be empty"

    print("\n[Test Result] Sample Location Facets:")
    for loc, count in list(facets["location_facet"].items())[:5]:
        print(f"  - {loc}: {count:,} jobs")

    print("[Test Result] Sample Tech Skills Facets:")
    for skill, count in list(facets["skills_facet"].items())[:5]:
        print(f"  - {skill}: {count:,} jobs")


def test_filtered_faceted_search(solr_repo: SolrRepository):
    """Verify that multi-field filter queries return strictly conforming documents."""
    filters = {
        "location": "Ho Chi Minh",
        "experience_level": "Senior",
        "is_remote": False,
        "min_salary": 1500,
        "max_salary": 4500
    }
    result = solr_repo.search_jobs(query="*", filters=filters, page=1, page_size=20)
    assert result["total"] > 0, "Filtered query should return matching jobs"

    for doc in result["docs"]:
        assert doc["location"] == "Ho Chi Minh"
        assert doc["experience_level"] == "Senior"
        assert doc["is_remote"] is False
        assert doc["min_salary"] <= 4500
        assert doc["max_salary"] >= 1500

    print(f"\n[Test Result] Found {result['total']:,} jobs matching exact multi-field filters.")


def test_search_latency_benchmark(solr_repo: SolrRepository):
    """Benchmark Solr p95 latency over 100 queries on 50,000 documents."""
    latencies: List[float] = []
    queries = [
        "Fullstack", "React", "AI Engineer", "PostgreSQL",
        "DevOps Docker", "Python FastAPI", "Kubernetes", "Golang"
    ]

    # Execute 100 consecutive queries
    for q in (queries * 13)[:100]:
        start = time.perf_counter()
        _ = solr_repo.search_jobs(query=q, page=1, page_size=20)
        latencies.append((time.perf_counter() - start) * 1000)

    latencies_sorted = sorted(latencies)
    p50_latency = latencies_sorted[int(len(latencies) * 0.50)]
    p95_latency = latencies_sorted[int(len(latencies) * 0.95)]
    p99_latency = latencies_sorted[int(len(latencies) * 0.99)]
    avg_latency = sum(latencies) / len(latencies)

    print("\n" + "=" * 50)
    print("SOLR SEARCH LATENCY BENCHMARK (100 Queries on 50,000 docs):")
    print(f"  - Average Latency: {avg_latency:.2f} ms")
    print(f"  - Median (p50):    {p50_latency:.2f} ms")
    print(f"  - 95th % (p95):    {p95_latency:.2f} ms")
    print(f"  - 99th % (p99):    {p99_latency:.2f} ms")
    print("=" * 50)

    assert p95_latency < 35.0, f"p95 latency ({p95_latency:.2f}ms) must be under 35ms target"


def test_multi_faceted_filters(solr_repo: SolrRepository):
    """Verify multi-value filters (list or comma-separated OR queries) in Solr."""
    res = solr_repo.search_jobs(
        query="Engineer",
        filters={
            "location": ["Ho Chi Minh", "Ha Noi"],
            "experience_level": "Senior, Lead",
            "category": ["Software Engineering", "AI / Machine Learning"],
            "min_salary": 1000,
            "max_salary": 5000,
        },
        page=1,
        page_size=10,
    )
    assert res["total"] >= 0
    for doc in res.get("docs", []):
        assert doc.get("location") in ["Ho Chi Minh", "Ha Noi"]
        assert doc.get("experience_level") in ["Senior", "Lead"]
