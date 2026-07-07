from abc import ABC, abstractmethod
from typing import Optional
from domain.models import SearchRequest, SearchResponse


class ProxyProvider(ABC):
    @abstractmethod
    async def get_proxy(self) -> Optional[str]:
        pass


class ParserClient(ABC):
    @abstractmethod
    async def search_directors(self, search_string: str, proxy: Optional[str] = None) -> list[dict]:
        pass

    @abstractmethod
    async def get_person_organizations(self, person_id: str, token: str, proxy: Optional[str] = None) -> list[dict]:
        pass


class SearchUseCase(ABC):
    @abstractmethod
    async def execute(self, request: SearchRequest) -> SearchResponse:
        pass


class MessageBroker(ABC):
    @abstractmethod
    async def publish_status(self, response: SearchResponse, request: SearchRequest):
        pass

    @abstractmethod
    async def publish_entity(self, entity: dict, response: SearchResponse, request: SearchRequest):
        pass
