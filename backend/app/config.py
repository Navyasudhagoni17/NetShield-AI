import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    # Defaults to local SQLite so the project runs instantly with zero setup.
    # Set DATABASE_URL to a PostgreSQL URL (as specified in the project brief)
    # e.g. postgresql://netshield:netshield@localhost:5432/netshield
    # to use PostgreSQL instead -- this is what docker-compose uses.
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./netshield.db")

    SECRET_KEY: str = os.getenv("SECRET_KEY", "netshield-dev-secret-change-in-production")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 12

    CORS_ORIGINS: list = os.getenv("CORS_ORIGINS", "http://localhost:5173,http://localhost:3000").split(",")

    # Bootstrap admin account (created automatically on first run)
    ADMIN_EMAIL: str = os.getenv("ADMIN_EMAIL", "admin@netshield.ai")
    ADMIN_PASSWORD: str = os.getenv("ADMIN_PASSWORD", "Admin@123")


settings = Settings()
