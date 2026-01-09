"""
Application Configuration Settings.

Manages all configuration parameters for the Trading API using Pydantic Settings.
Supports environment variables and .env file for configuration.
"""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """
    Application settings with environment variable support.
    
    Attributes:
        api_title: Title displayed in API documentation
        api_description: Description for API documentation
        api_version: Current API version
        host: Server host address
        port: Server port number
        debug: Enable debug mode with auto-reload
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR)
    """
    
    # API Settings
    api_title: str = "Bajaj Broking Trading API"
    api_description: str = "Simulated Trading API for Bajaj Broking"
    api_version: str = "1.0.0"
    
    # Server Settings
    host: str = "0.0.0.0"
    port: int = 8000
    debug: bool = True
    
    # Logging
    log_level: str = "INFO"
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
