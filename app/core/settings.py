from pydantic import BaseModel
from pydantic_settings import SettingsConfigDict
from pydantic_settings_yaml import YamlBaseSettings


class PathSettings(BaseModel):
    locales: str


class TasksSettings(BaseModel):
    moderation_schedule: str
    search_timeout: int


class Settings(YamlBaseSettings):
    paths: PathSettings
    tasks: TasksSettings
    use_proxy: bool

    model_config = SettingsConfigDict(
        yaml_file="settings.yml"
    )


settings = Settings()
