from os import getenv

from pydantic import AnyHttpUrl, BaseModel


class Settings(BaseModel):
    api_base_url: AnyHttpUrl

    @classmethod
    def from_env(cls) -> "Settings":
        api_base_url = getenv("API_BASE_URL")
        if api_base_url is None or not api_base_url.strip():
            raise RuntimeError("API_BASE_URL is required")
        return cls(api_base_url=api_base_url)
