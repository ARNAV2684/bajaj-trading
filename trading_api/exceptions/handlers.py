"""
Custom Exceptions and FastAPI Exception Handlers.

This module provides:
- Custom exception classes for API error handling
- Centralized exception handlers for consistent error responses
- Standard error response format across all endpoints
"""

from datetime import datetime

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from pydantic import BaseModel, ConfigDict


class ErrorResponse(BaseModel):
    """Standard error response format for all API errors."""
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "timestamp": "2026-01-08T10:30:00",
                "status": 400,
                "error": "Bad Request",
                "message": "Invalid request parameter",
                "path": "/api/v1/orders",
            }
        }
    )

    timestamp: datetime
    status: int
    error: str
    message: str
    path: str


class BadRequestException(Exception):
    """Exception for 400 Bad Request errors."""
    def __init__(self, message: str):
        self.message = message
        super().__init__(self.message)


class NotFoundException(Exception):
    """Exception for 404 Not Found errors."""
    def __init__(self, message: str):
        self.message = message
        super().__init__(self.message)


class ConflictException(Exception):
    """Exception for 409 Conflict errors."""
    def __init__(self, message: str):
        self.message = message
        super().__init__(self.message)


def register_exception_handlers(app: FastAPI) -> None:
    """Register all exception handlers with the FastAPI app."""
    
    @app.exception_handler(BadRequestException)
    async def bad_request_handler(request: Request, exc: BadRequestException) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content=ErrorResponse(
                timestamp=datetime.now(),
                status=400,
                error="Bad Request",
                message=exc.message,
                path=str(request.url.path)
            ).model_dump(mode='json')
        )
    
    @app.exception_handler(NotFoundException)
    async def not_found_handler(request: Request, exc: NotFoundException) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content=ErrorResponse(
                timestamp=datetime.now(),
                status=404,
                error="Not Found",
                message=exc.message,
                path=str(request.url.path)
            ).model_dump(mode='json')
        )
    
    @app.exception_handler(ConflictException)
    async def conflict_handler(request: Request, exc: ConflictException) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content=ErrorResponse(
                timestamp=datetime.now(),
                status=409,
                error="Conflict",
                message=exc.message,
                path=str(request.url.path)
            ).model_dump(mode='json')
        )
    
    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(
        request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        # Extract meaningful error message from validation errors
        errors = exc.errors()
        if errors:
            first_error = errors[0]
            field = ".".join(str(loc) for loc in first_error.get("loc", []))
            msg = first_error.get("msg", "Validation error")
            message = f"{field}: {msg}"
        else:
            message = "Validation error"
        
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content=ErrorResponse(
                timestamp=datetime.now(),
                status=400,
                error="Bad Request",
                message=message,
                path=str(request.url.path)
            ).model_dump(mode='json')
        )
    
    @app.exception_handler(Exception)
    async def general_exception_handler(request: Request, exc: Exception) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponse(
                timestamp=datetime.now(),
                status=500,
                error="Internal Server Error",
                message="An unexpected error occurred",
                path=str(request.url.path)
            ).model_dump(mode='json')
        )
