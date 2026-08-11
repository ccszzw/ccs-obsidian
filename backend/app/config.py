from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str = "流浪动物防重复救助系统"
    APP_VERSION: str = "0.1.0"
    DEBUG: bool = True
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    DATABASE_URL: str = "sqlite:///./dev.db"
    REDIS_URL: str = "redis://localhost:6379/0"

    JWT_SECRET_KEY: str = "change-me"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = 10080

    WX_APPID: str = ""
    WX_SECRET: str = ""

    # 管理员 openid 白名单(逗号分隔);命中即自动提升为 admin 角色
    ADMIN_OPENIDS: str = ""

    OSS_ENDPOINT: str = ""
    OSS_ACCESS_KEY_ID: str = ""
    OSS_ACCESS_KEY_SECRET: str = ""
    OSS_BUCKET_NAME: str = ""

    AI_API_KEY: str = ""
    AI_API_BASE_URL: str = ""
    AI_MODEL: str = ""

    # 重复检测参数
    DUP_LOCATION_THRESHOLD_METERS: float = 500.0
    DUP_TEXT_SCORE_WEIGHT: float = 0.3
    DUP_IMAGE_SCORE_WEIGHT: float = 0.5
    DUP_LOCATION_SCORE_WEIGHT: float = 0.2
    DUP_TOTAL_THRESHOLD: float = 0.6

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    @property
    def admin_openid_set(self) -> set[str]:
        return {x.strip() for x in self.ADMIN_OPENIDS.split(",") if x.strip()}


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
