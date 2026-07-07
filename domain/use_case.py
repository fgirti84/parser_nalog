import asyncio
import time
from datetime import datetime
from domain.models import (
    SearchRequest, SearchResponse, SearchStatusResponse
)
from domain.ports import ProxyProvider, ParserClient, MessageBroker
from infrastructure.config import settings


class SearchDirectorUseCase:
    def __init__(
        self,
        parser_client: ParserClient,
        proxy_provider: ProxyProvider,
        message_broker: MessageBroker = None,
    ):
        self.parser_client = parser_client
        self.proxy_provider = proxy_provider
        self.message_broker = message_broker

    async def execute(self, request: SearchRequest) -> SearchResponse:
        start = time.monotonic()
        entities = []
        success = True
        error = None

        try:
            proxy = await self.proxy_provider.get_proxy()
            persons_raw = await self.parser_client.search_directors(
                request.search_string, proxy
            )

            persons = persons_raw[:100]
            batch_size = settings.batch_size
            delay = settings.request_delay
            # сделано для оптимизации и обхода блока на запросы(пока лучшего не смог придумать, возможно нужно разбивать на прокси)
            for i in range(0, len(persons), batch_size):
                batch = persons[i : i + batch_size]
                tasks = [self._fetch_organizations(p, proxy) for p in batch]
                results = await asyncio.gather(*tasks, return_exceptions=True)

                for r in results:
                    if isinstance(r, Exception):
                        continue
                    entities.extend(r)

                if i + batch_size < len(persons):
                    await asyncio.sleep(delay)

        except Exception as e:
            success = False
            error = str(e)

        collect_time = datetime.now().isoformat()
        duration = round(time.monotonic() - start, 2)

        response = SearchResponse(
            success=success,
            error=error,
            duration=duration,
            collect_time=collect_time,
            total=len(entities),
            entities=entities,
        )

        if self.message_broker:
            await self.message_broker.publish_status(response, request)
            for entity in entities:
                await self.message_broker.publish_entity(entity, response, request)

        return response

    async def _fetch_organizations(
        self, person: dict, proxy: str | None
    ) -> list[dict]:
        orgs_raw = await self.parser_client.get_person_organizations(
            person["name"].upper(), person["token"], proxy
        )

        result = []
        for org_data in orgs_raw[:100]:
            result.append({"person": person, "organization": org_data})
        return result