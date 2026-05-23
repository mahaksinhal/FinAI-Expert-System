import os

class Settings:
    PROJECT_NAME: str = "FinAI Expert System"
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./financial_advisory.db")
    JWT_SECRET_KEY: str = os.getenv("JWT_SECRET_KEY", "b39d1bdfd93f77b7ee11883d6a4a7cf5287be115df2000ea54e3d96cb75b1123") # Standard dummy key for local execution
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

settings = Settings()
