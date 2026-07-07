from domain.use_case import SearchDirectorUseCase
from domain.ports import ProxyProvider, ParserClient, MessageBroker
from infrastructure.config import settings
from infrastructure.proxy import StubProxyProvider, HttpProxyProvider
from infrastructure.parser import NalogParserClient
from infrastructure.message_broker import RabbitKafkaMessageBroker


_proxy_provider: ProxyProvider | None = None
_parser_client: ParserClient | None = None
_message_broker: MessageBroker | None = None


def get_proxy_provider() -> ProxyProvider:
    global _proxy_provider
    if _proxy_provider is not None:
        return _proxy_provider
    if settings.proxy_enabled and settings.proxy_url:
        _proxy_provider = HttpProxyProvider(settings.proxy_url)
    else:
        _proxy_provider = StubProxyProvider()
    return _proxy_provider


def get_parser_client() -> ParserClient:
    global _parser_client
    if _parser_client is not None:
        return _parser_client
    _parser_client = NalogParserClient()
    return _parser_client


async def get_message_broker() -> MessageBroker | None:
    global _message_broker
    if _message_broker is not None:
        return _message_broker
    broker = RabbitKafkaMessageBroker()
    try:
        await broker.connect()
        _message_broker = broker
        return broker
    except Exception:
        return None


async def get_search_use_case() -> SearchDirectorUseCase:
    proxy_provider = get_proxy_provider()
    parser_client = get_parser_client()
    broker = await get_message_broker()
    return SearchDirectorUseCase(
        parser_client=parser_client,
        proxy_provider=proxy_provider,
        message_broker=broker,
    )
