"""
SDK Exceptions for the Trading API Client.

This module defines custom exceptions that mirror HTTP error responses
from the Trading API, providing meaningful error handling for SDK users.
"""


class TradingApiException(Exception):
    """
    Base exception for all Trading API errors.
    
    Attributes:
        message: Human-readable error description
        status_code: HTTP status code from the API
        error_type: Category of error (e.g., "Bad Request", "Not Found")
    """
    
    def __init__(self, message: str, status_code: int = 0, error_type: str = "Unknown"):
        self.message = message
        self.status_code = status_code
        self.error_type = error_type
        super().__init__(self.message)
    
    def __str__(self) -> str:
        return f"{self.error_type} ({self.status_code}): {self.message}"
    
    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(message={self.message!r}, status_code={self.status_code})"


class BadRequestException(TradingApiException):
    """Exception for 400 Bad Request errors."""
    
    def __init__(self, message: str):
        super().__init__(message, status_code=400, error_type="Bad Request")


class NotFoundException(TradingApiException):
    """Exception for 404 Not Found errors."""
    
    def __init__(self, message: str):
        super().__init__(message, status_code=404, error_type="Not Found")


class ConflictException(TradingApiException):
    """Exception for 409 Conflict errors."""
    
    def __init__(self, message: str):
        super().__init__(message, status_code=409, error_type="Conflict")


class ServerException(TradingApiException):
    """Exception for 5xx Server errors."""
    
    def __init__(self, message: str, status_code: int = 500):
        super().__init__(message, status_code=status_code, 
                        error_type="Server Error")
