from typing import Any, Dict, Optional
from fastapi import Request, status
from fastapi.responses import JSONResponse
from pydantic import ValidationError


class AppException(Exception):
    """Base application exception with HTTP status code and details."""
    def __init__(
        self,
        message: str,
        status_code: int = status.HTTP_400_BAD_REQUEST,
        details: Optional[Dict[str, Any]] = None
    ):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.details = details or {}


class EntityNotFoundError(AppException):
    """Raised when an entity is not found in database or search core."""
    def __init__(self, entity_name: str, entity_id: Any):
        super().__init__(
            message=f"{entity_name} with id '{entity_id}' was not found.",
            status_code=status.HTTP_404_NOT_FOUND,
            details={"entity_name": entity_name, "entity_id": str(entity_id)}
        )


class SearchEngineError(AppException):
    """Raised when Solr or Search Engine query fails."""
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(
            message=f"Search Engine Error: {message}",
            status_code=status.HTTP_502_BAD_GATEWAY,
            details=details or {}
        )


class InvalidFilterError(AppException):
    """Raised when query or filter parameters are invalid."""
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(
            message=f"Invalid Filter: {message}",
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            details=details or {}
        )


async def app_exception_handler(request: Request, exc: AppException) -> JSONResponse:
    """Handles custom AppExceptions uniformly across all endpoints."""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "status": "error",
            "message": exc.message,
            "details": exc.details,
            "path": request.url.path
        }
    )


async def generic_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Handles unhandled internal exceptions without leaking traceback."""
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "status": "error",
            "message": "An unexpected internal server error occurred.",
            "details": {"error_type": exc.__class__.__name__},
            "path": request.url.path
        }
    )
