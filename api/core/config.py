from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    DB_HOST: str = "db"
    DB_PORT: int = 5432
    DB_HOST_PORT: int | None = None
    DB_NAME: str = "app"
    DB_USER: str = "postgres"
    DB_PASSWORD: str = "postgres"

    RABBIT_HOST: str = "rabbitmq"
    RABBIT_PORT: int = 5672
    RABBIT_USER: str = "guest"
    RABBIT_PASSWORD: str = "guest"

    RABBITMQ_QUEUE: str = "payments.new"
    RABBITMQ_DLQ: str = "payments.dlq"
    API_KEY: str = "secret-key"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    @property
    def DATABASE_URL(self) -> str:
        return (
            f"postgresql+asyncpg://{self.DB_USER}:{self.DB_PASSWORD}@"
            f"{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
        )

    @property
    def RABBIT_URL(self) -> str:
        return (
            f"amqp://{self.RABBIT_USER}:{self.RABBIT_PASSWORD}@"
            f"{self.RABBIT_HOST}:{self.RABBIT_PORT}/"
        )


settings = Settings()
