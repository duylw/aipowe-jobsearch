import sys
import os
from uuid import uuid4
from unittest.mock import MagicMock
import pytest

# Ensure backend root is in sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from app.services.job_service import JobService
from app.schemas.job import JobFilterParams
from app.core.exceptions import EntityNotFoundError


def test_job_service_list_jobs_fallback_postgres():
    """Verify JobService falls back cleanly to PostgreSQL repository when Solr is omitted."""
    mock_job_repo = MagicMock()
    mock_job = MagicMock()
    mock_job.id = uuid4()
    mock_job.title = "Senior Python Engineer"
    mock_job.company.name = "Test Company"
    mock_job.company.logo_url = None
    mock_job.category.name = "Backend"
    mock_job.location = "Ho Chi Minh"
    mock_job.employment_type = "Full-time"
    mock_job.experience_level = "Senior"
    mock_job.min_salary = 2000
    mock_job.max_salary = 4000
    mock_job.currency = "USD"
    mock_job.is_remote = False
    mock_job.skills = []
    mock_job.posted_at = "2026-08-28T00:00:00"

    mock_job_repo.get_paginated.return_value = ([mock_job], 100)

    service = JobService(job_repository=mock_job_repo, solr_repository=None)
    params = JobFilterParams(page=1, page_size=10, min_salary=1500, include_facets=False)

    result, cache_status = service.list_jobs(params)

    assert result.status == "success"
    assert cache_status in ["HIT", "MISS"]
    assert result.pagination.total == 100
    assert result.pagination.page == 1
    assert len(result.items) == 1
    assert result.items[0].title == "Senior Python Engineer"
    mock_job_repo.get_paginated.assert_called_once()


def test_job_service_get_detail_not_found():
    """Verify JobService raises EntityNotFoundError when job does not exist."""
    mock_job_repo = MagicMock()
    mock_job_repo.get_by_id_with_relations.return_value = None

    service = JobService(job_repository=mock_job_repo)
    non_existent_id = uuid4()

    with pytest.raises(EntityNotFoundError) as exc_info:
        service.get_job_detail(non_existent_id)

    assert exc_info.value.status_code == 404
    assert str(non_existent_id) in exc_info.value.message
