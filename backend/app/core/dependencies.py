from typing import Generator
from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.solr import SolrClient, get_solr_client
from app.core.redis import get_redis_client
from app.core.embeddings import EmbeddingClient, get_embedding_client
from app.repositories.job_repository import JobRepository
from app.repositories.company_repository import CompanyRepository
from app.repositories.solr_repository import SolrRepository
from app.services.cache_service import CacheService
from app.services.job_service import JobService
from app.services.company_service import CompanyService
from app.services.health_service import HealthService
from app.services.hybrid_search_service import HybridSearchService


def get_solr_client_dep() -> SolrClient:
    return get_solr_client()


def get_cache_service() -> CacheService:
    return CacheService(client=get_redis_client())


def get_embedding_client_dep() -> EmbeddingClient:
    return get_embedding_client()


def get_job_repository(db: Session = Depends(get_db)) -> JobRepository:
    return JobRepository(db=db)


def get_company_repository(db: Session = Depends(get_db)) -> CompanyRepository:
    return CompanyRepository(db=db)


def get_solr_repository(client: SolrClient = Depends(get_solr_client_dep)) -> SolrRepository:
    return SolrRepository(client=client)


def get_job_service(
    job_repo: JobRepository = Depends(get_job_repository),
    solr_repo: SolrRepository = Depends(get_solr_repository),
    cache_service: CacheService = Depends(get_cache_service),
) -> JobService:
    return JobService(job_repository=job_repo, solr_repository=solr_repo, cache_service=cache_service)


def get_hybrid_search_service(
    solr_repo: SolrRepository = Depends(get_solr_repository),
    embedder: EmbeddingClient = Depends(get_embedding_client_dep),
    cache_service: CacheService = Depends(get_cache_service),
) -> HybridSearchService:
    return HybridSearchService(solr_repository=solr_repo, embedding_client=embedder, cache_service=cache_service)


def get_company_service(
    company_repo: CompanyRepository = Depends(get_company_repository),
) -> CompanyService:
    return CompanyService(company_repository=company_repo)


def get_health_service(db: Session = Depends(get_db)) -> HealthService:
    return HealthService(db=db)
