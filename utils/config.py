"""utils/config.py — Load environment variables and provide a typed config object."""

import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()


@dataclass
class Config:
    # Database
    db_host: str = os.getenv("DB_HOST", "localhost")
    db_port: int = int(os.getenv("DB_PORT", 5432))
    db_name: str = os.getenv("DB_NAME", "ecommerce_intelligence")
    db_user: str = os.getenv("DB_USER", "postgres")
    db_password: str = os.getenv("DB_PASSWORD", "")

    # Scraping
    delay_min: float = float(os.getenv("SCRAPE_DELAY_MIN", 2))
    delay_max: float = float(os.getenv("SCRAPE_DELAY_MAX", 5))
    max_retries: int = int(os.getenv("MAX_RETRIES", 3))
    timeout: int = int(os.getenv("REQUEST_TIMEOUT", 30))
    use_proxy: bool = os.getenv("USE_PROXY", "false").lower() == "true"
    proxy_url: str = os.getenv("PROXY_URL", "")

    # App
    log_level: str = os.getenv("LOG_LEVEL", "INFO")
    data_dir: str = os.getenv("DATA_DIR", "data")
    reports_dir: str = os.getenv("REPORTS_DIR", "reports")

    @property
    def db_url(self) -> str:
        return (
            f"postgresql://{self.db_user}:{self.db_password}"
            f"@{self.db_host}:{self.db_port}/{self.db_name}"
        )


config = Config()
