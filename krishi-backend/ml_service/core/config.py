import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
_CORE_DIR = Path(__file__).resolve().parent
_SERVICE_DIR = _CORE_DIR.parent
_PROJECT_DIR = _SERVICE_DIR.parent

# Load known .env locations so runtime works regardless of current working directory.
for _env_path in (
    _SERVICE_DIR / ".env",
    _PROJECT_DIR / "ml-service" / ".env",  # legacy duplicate folder
    _PROJECT_DIR / "docker" / ".env",
    Path.cwd() / ".env",
):
    try:
        if _env_path.exists():
            load_dotenv(dotenv_path=_env_path, override=False)
    except Exception:
        pass


def _first_env(*names: str, default: str = '') -> str:
    for name in names:
        value = os.getenv(name, '').strip()
        if value:
            return value
    return default


class Config:
    """Configuration class for ML Service."""

    # API Keys
    DATA_GOV_API_KEY = _first_env('DATA_GOV_IN_API_KEY', 'DATA_GOV_API_KEY')
    OPENROUTER_API_KEY = _first_env('OPENROUTER_API_KEY')
    OPENAI_API_KEY = _first_env('OPENAI_API_KEY', 'AI_API_KEY')
    OPENWEATHER_API_KEY = _first_env(
        'OPENWEATHER_API_KEY',
        'WEATHER_API_KEY',
        default='test-key-12345',
    )

    # Service URLs
    BACKEND_URL = os.getenv('BACKEND_URL', 'http://localhost:8081')
    DATABASE_URL = os.getenv('DATABASE_URL', 'postgresql://postgres:postgres@localhost:5432/krishi_db')

    # Model Paths
    DISEASE_MODEL_PATH = os.getenv('DISEASE_MODEL_PATH', './models/plant_disease_model.h5')
    YIELD_MODEL_PATH = os.getenv('YIELD_MODEL_PATH', './models/yield_prediction_model.pkl')
    SOIL_MODEL_PATH = os.getenv('SOIL_MODEL_PATH', './models/soil_analysis_model.pkl')

    # Server Configuration
    HOST = _first_env('HOST', default='0.0.0.0')
    PORT = int(os.getenv('PORT', '8000'))
    DEBUG = os.getenv('DEBUG', 'False').lower() == 'true'

    # OpenRouter Configuration
    OPENROUTER_BASE_URL = 'https://openrouter.ai/api/v1'
    OPENROUTER_MODEL = _first_env('OPENROUTER_MODEL', default='google/gemini-pro')

    # Data.gov.in Configuration
    AGMARKNET_BASE_URL = 'https://api.data.gov.in/resource'

    @classmethod
    def validate(cls):
        """Validate required configuration."""
        required = {
            'DATA_GOV_API_KEY': cls.DATA_GOV_API_KEY,
            'AI_KEY': cls.OPENROUTER_API_KEY or cls.OPENAI_API_KEY,
        }

        missing = [key for key, value in required.items() if not value]

        if missing:
            print(f"[WARN] Missing API keys: {', '.join(missing)}")
            print('   Some features may not work properly.')
        else:
            print('[OK] All API keys configured')

        return len(missing) == 0

    @classmethod
    def print_config(cls):
        """Print configuration (without sensitive data)."""
        print('\n' + '=' * 50)
        print('ML Service Configuration')
        print('=' * 50)
        print(f'Backend URL: {cls.BACKEND_URL}')
        print(f"Database URL: {cls.DATABASE_URL.split('@')[1] if '@' in cls.DATABASE_URL else 'Not configured'}")
        print(f'Host: {cls.HOST}:{cls.PORT}')
        print(f'Debug Mode: {cls.DEBUG}')
        print(f"Data.gov.in API: {'Configured' if cls.DATA_GOV_API_KEY else 'Missing'}")
        print(f"OpenRouter API: {'Configured' if cls.OPENROUTER_API_KEY else 'Missing'}")
        print(f"OpenAI API: {'Configured' if cls.OPENAI_API_KEY else 'Missing'}")
        print(f"OpenWeather API: {'Configured' if cls.OPENWEATHER_API_KEY else 'Missing'}")
        print('=' * 50 + '\n')


# Validate on import
Config.validate()
