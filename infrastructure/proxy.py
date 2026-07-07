from typing import Optional
from domain.ports import ProxyProvider


class StubProxyProvider(ProxyProvider):
    async def get_proxy(self) -> Optional[str]:
        return None


class HttpProxyProvider(ProxyProvider):
    def __init__(self, proxy_url: str):
        self.proxy_url = proxy_url

    async def get_proxy(self) -> Optional[str]:
        return self.proxy_url
