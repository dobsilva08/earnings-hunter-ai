import os
from dataclasses import dataclass
from dotenv import load_dotenv
load_dotenv()
@dataclass(frozen=True)
class Settings:
    pinterest_access_token: str = os.getenv('PINTEREST_ACCESS_TOKEN', '')
    pinterest_board_id: str = os.getenv('PINTEREST_BOARD_ID', '')
    profile_handle: str = os.getenv('PINTEREST_PROFILE_HANDLE', 'vitrinepin08')
    meli_access_token: str = os.getenv('MELI_ACCESS_TOKEN', '')
    site_id: str = os.getenv('MELI_SITE_ID', 'MLB')
    timezone: str = os.getenv('TIMEZONE', 'America/Sao_Paulo')
    daily_limit: int = int(os.getenv('DAILY_PIN_LIMIT', '5'))
    auto_publish: bool = os.getenv('AUTO_PUBLISH', 'false').lower() == 'true'
    min_score: int = int(os.getenv('MIN_PRODUCT_SCORE', '60'))
    database_path: str = os.getenv('DATABASE_PATH', 'data/vitrinepin.sqlite3')
    database_url: str = os.getenv('DATABASE_URL', '')
    product_queries: str = os.getenv('PRODUCT_QUERIES', 'organizacao cozinha,beleza casa,eletronicos utilidades')
settings = Settings()
