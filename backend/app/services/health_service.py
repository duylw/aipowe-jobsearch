import time
from datetime import datetime, timezone
from typing import Dict
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.solr import get_solr_client
from app.core.mongo import get_mongo_db
from app.schemas.common import HealthCheckResponse, ServiceHealthItem
import redis


class HealthService:
    """
    Service verifying operational status and round-trip latencies of the Multi-DB infrastructure.
    """

    def __init__(self, db: Session):
        self.db = db

    def check_health(self) -> HealthCheckResponse:
        services: Dict[str, ServiceHealthItem] = {}
        all_healthy = True

        # 1. PostgreSQL Check
        start = time.perf_counter()
        try:
            self.db.execute(text("SELECT 1"))
            latency = (time.perf_counter() - start) * 1000
            services["postgres"] = ServiceHealthItem(status="healthy", latency_ms=round(latency, 2))
        except Exception as e:
            all_healthy = False
            services["postgres"] = ServiceHealthItem(status="unhealthy", details={"error": str(e)})

        # 2. Apache Solr Check
        start = time.perf_counter()
        try:
            solr = get_solr_client()
            if solr.ping():
                latency = (time.perf_counter() - start) * 1000
                services["solr"] = ServiceHealthItem(
                    status="healthy",
                    latency_ms=round(latency, 2),
                    details={"core": settings.SOLR_CORE}
                )
            else:
                all_healthy = False
                services["solr"] = ServiceHealthItem(status="unhealthy", details={"error": "Ping failed"})
        except Exception as e:
            all_healthy = False
            services["solr"] = ServiceHealthItem(status="unhealthy", details={"error": str(e)})

        # 3. MongoDB Check
        start = time.perf_counter()
        try:
            mongo_db = get_mongo_db()
            mongo_db.command("ping")
            latency = (time.perf_counter() - start) * 1000
            services["mongodb"] = ServiceHealthItem(
                status="healthy",
                latency_ms=round(latency, 2),
                details={"database": settings.MONGO_DB}
            )
        except Exception as e:
            all_healthy = False
            services["mongodb"] = ServiceHealthItem(status="unhealthy", details={"error": str(e)})

        # 4. Redis Check
        start = time.perf_counter()
        try:
            r = redis.Redis.from_url(settings.sync_redis_url, socket_timeout=2.0)
            if r.ping():
                latency = (time.perf_counter() - start) * 1000
                services["redis"] = ServiceHealthItem(status="healthy", latency_ms=round(latency, 2))
            else:
                all_healthy = False
                services["redis"] = ServiceHealthItem(status="unhealthy")
            r.close()
        except Exception as e:
            all_healthy = False
            services["redis"] = ServiceHealthItem(status="unhealthy", details={"error": str(e)})

        overall_status = "healthy" if all_healthy else "degraded"

        return HealthCheckResponse(
            status=overall_status,
            environment=settings.APP_ENV,
            timestamp=datetime.now(timezone.utc).isoformat(),
            services=services,
        )
