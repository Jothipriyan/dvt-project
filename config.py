import os

class Config:
    """Configuration class to hold API keys and other settings."""
    # It's recommended to set your API key as an environment variable
    # for better security.
    GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "AIzaSyD6TsHCzsNgT79Tj8b-BNiUx-6xOUssxSg")
