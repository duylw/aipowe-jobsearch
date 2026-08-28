import sys
import os
from uuid import uuid4
from datetime import datetime
from unittest.mock import MagicMock
import pytest

# Ensure backend root is in sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from app.services.company_service import CompanyService
from app.core.exceptions import EntityNotFoundError


def test_company_service_get_detail_success():
    mock_company_repo = MagicMock()
    mock_company = MagicMock()
    comp_id = uuid4()
    mock_company.id = comp_id
    mock_company.name = "ZIGExN Corp"
    mock_company.website = "https://zigexn.vn"
    mock_company.logo_url = None
    mock_company.location = "Ho Chi Minh"
    mock_company.created_at = datetime.now()

    mock_company_repo.get_by_id.return_value = mock_company
    mock_company_repo.get_active_jobs_count.return_value = 15

    service = CompanyService(company_repository=mock_company_repo)
    result = service.get_company_detail(comp_id)

    assert result.id == comp_id
    assert result.name == "ZIGExN Corp"
    assert result.active_jobs_count == 15
    mock_company_repo.get_by_id.assert_called_once_with(comp_id)


def test_company_service_not_found():
    mock_company_repo = MagicMock()
    mock_company_repo.get_by_id.return_value = None

    service = CompanyService(company_repository=mock_company_repo)
    fake_id = uuid4()

    with pytest.raises(EntityNotFoundError) as exc_info:
        service.get_company_detail(fake_id)

    assert exc_info.value.status_code == 404
