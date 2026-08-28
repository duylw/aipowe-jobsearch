import random
from locust import HttpUser, task, between

SEARCH_QUERIES = [
    "Python",
    "FastAPI",
    "React",
    "Fullstack",
    "PostgreSQL",
    "Apache Solr",
    "Kubernetes",
    "Docker",
    "DevOps",
    "Backend",
    "Frontend",
    "Golang",
    "Machine Learning",
    "TypeScript",
    "Senior Engineer",
]

HYBRID_NL_QUERIES = [
    "Senior Python backend engineer with PostgreSQL and Redis caching",
    "Cloud Infrastructure DevOps Kubernetes Terraform specialist",
    "Modern React TypeScript Single Page Application UI developer",
    "Fullstack Engineer with Go microservices and Solr search engine",
    "AI Machine Learning engineer with vector embeddings and LLMs",
]

LOCATIONS = ["Ho Chi Minh", "Ha Noi", "Da Nang", "Tokyo", "Remote", "Singapore"]
CATEGORIES = ["Software Engineering", "AI / Machine Learning", "Cloud / DevOps", "Frontend Development"]
EXPERIENCES = ["Junior", "Middle", "Senior", "Lead"]
PREFIXES = ["py", "re", "dev", "kub", "doc", "fas", "ful", "sol", "jav", "bac"]


class JobAggregatorUser(HttpUser):
    """
    Simulates real user browsing behavior on the Job Aggregator Platform:
    - High-frequency search & faceted filtering (exercising Redis Cache-Aside & Solr)
    - Two-stage AI Hybrid Search queries (exercising Vector Cosine & RRF)
    - Auto-complete suggestion queries
    - Job detail modal lookups
    """
    wait_time = between(0.05, 0.25)  # Fast interactive realistic user behavior
    job_ids = []

    @task(60)
    def search_jobs_facet_filter(self):
        """Standard Solr & Redis Cache-Aside search with random faceted filters."""
        query = random.choice(SEARCH_QUERIES) if random.random() > 0.3 else ""
        location = random.choice(LOCATIONS) if random.random() > 0.5 else ""
        category = random.choice(CATEGORIES) if random.random() > 0.6 else ""
        is_remote = "true" if random.random() > 0.5 else ""
        min_salary = random.choice([0, 1000, 2000, 3000]) if random.random() > 0.5 else 0
        page = random.randint(1, 3)

        params = []
        if query: params.append(f"query={query}")
        if location: params.append(f"location={location}")
        if category: params.append(f"category={category}")
        if is_remote: params.append(f"is_remote={is_remote}")
        if min_salary > 0: params.append(f"min_salary={min_salary}")
        params.append(f"page={page}")
        params.append("page_size=20")

        url = f"/api/v1/jobs?{'&'.join(params)}"
        with self.client.get(url, name="/api/v1/jobs [Search & Facets]", catch_response=True) as resp:
            if resp.status_code == 200:
                data = resp.json()
                items = data.get("items", [])
                if items and len(self.job_ids) < 500:
                    for itm in items[:3]:
                        if "id" in itm:
                            self.job_ids.append(itm["id"])
                resp.success()
            else:
                resp.failure(f"HTTP {resp.status_code}: {resp.text[:100]}")

    @task(20)
    def hybrid_search_ai(self):
        """Two-Stage AI Hybrid Search (Solr BM25 + FastEmbed Dense Vectors + RRF k=60)."""
        payload = {
            "query": random.choice(HYBRID_NL_QUERIES),
            "top_k": 10,
            "candidate_limit": 50,
            "is_remote": True if random.random() > 0.5 else None,
            "rrf_k": 60,
        }
        with self.client.post("/api/v1/jobs/hybrid-search", json=payload, name="/api/v1/jobs/hybrid-search [AI RRF]", catch_response=True) as resp:
            if resp.status_code == 200:
                resp.success()
            else:
                resp.failure(f"HTTP {resp.status_code}: {resp.text[:100]}")

    @task(10)
    def get_facets(self):
        """Fetch aggregated search facets."""
        self.client.get("/api/v1/jobs/facets", name="/api/v1/jobs/facets")

    @task(5)
    def get_auto_suggest(self):
        """Fetch auto-complete suggestions from Solr."""
        prefix = random.choice(PREFIXES)
        self.client.get(f"/api/v1/jobs/suggestions?prefix={prefix}&limit=6", name="/api/v1/jobs/suggestions")

    @task(5)
    def get_job_detail(self):
        """Fetch full 3NF job details."""
        if self.job_ids:
            job_id = random.choice(self.job_ids)
            self.client.get(f"/api/v1/jobs/{job_id}", name="/api/v1/jobs/{id} [Detail]")
        else:
            self.client.get("/api/v1/health", name="/api/v1/health")
