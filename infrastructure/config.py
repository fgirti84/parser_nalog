from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "Parser directors pb.nalog"

    rmq_url: str = Field(..., env="RMQ_URL")
    rmq_search_queue: str = Field(..., env="RMQ_SEARCH_QUEUE")
    rmq_status_queue: str = Field(..., env="RMQ_STATUS_QUEUE")

    kafka_bootstrap: str = Field(..., env="KAFKA_BOOTSTRAP")
    kafka_topic: str = Field(..., env="KAFKA_TOPIC")

    proxy_enabled: bool = Field(False, env="PROXY_ENABLED")
    proxy_url: str = Field("", env="PROXY_URL")

    max_retries: int = Field(3, env="MAX_RETRIES")
    request_timeout: int = Field(30, env="REQUEST_TIMEOUT")

    request_delay: float = Field(1.0, env="REQUEST_DELAY")
    batch_size: int = Field(5, env="BATCH_SIZE")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"


settings = Settings()