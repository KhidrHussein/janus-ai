"""Configuration management for Janus AI."""
import os
from pathlib import Path
from dotenv import load_dotenv

# OpenAI Configuration
class OpenAIConfig:
    """Configuration for the OpenAI API."""
    
    # Explicitly load .env file from the project root on import
    _env_path = Path(__file__).parent.parent / '.env'
    if _env_path.exists():
        load_dotenv(dotenv_path=_env_path)
    else:
        # Fallback for different execution contexts
        load_dotenv()
    
    # Use a property to get the API key dynamically, ensuring it's always read after loading
    @staticmethod
    def get_api_key() -> str:
        return os.getenv('OPENAI_API_KEY')
    
    API_KEY = get_api_key() # Now call the function to retrieve the key
    MODEL = os.getenv('OPENAI_MODEL', 'gpt-4')
    TEMPERATURE = float(os.getenv('OPENAI_TEMPERATURE', '0.2'))
    MAX_TOKENS = int(os.getenv('OPENAI_MAX_TOKENS', '4000'))

# Translation Configuration
class TranslationConfig:
    CONFIDENCE_THRESHOLD = 0.7