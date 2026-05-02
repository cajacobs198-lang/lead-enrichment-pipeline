from abc import ABC, abstractmethod
from typing import Optional
import httpx
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type


class Provider(ABC):
    name: str
    timeout_s: float = 8.0

    def __init__(self, api_key: str = ""):
        self.api_key = api_key

    @abstractmethod
    async def fetch_company(self, domain: str) -> Optional[dict]:
        ...

    @abstractmethod
    async def fetch_person(self, email: str) -> Optional[dict]:
        ...

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=0.5, min=0.5, max=4),
        retry=retry_if_exception_type((httpx.TimeoutException, httpx.ConnectError)),
        reraise=True,
    )
    async def _get(self, url: str, **kwargs) -> httpx.Response:
        async with httpx.AsyncClient(timeout=self.timeout_s) as client:
            r = await client.get(url, **kwargs)
            r.raise_for_status()
            return r
