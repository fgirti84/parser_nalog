import asyncio
import json
import logging
import time
from typing import Optional

import aiohttp

from domain.ports import ParserClient
from infrastructure.config import settings

logger = logging.getLogger(__name__)


class NalogParserClient(ParserClient):
    BASE_URL = "https://pb.nalog.ru"

    def __init__(self):
        self.session: Optional[aiohttp.ClientSession] = None
        self._cookie_jar: Optional[str] = None

    async def _get_session(self) -> aiohttp.ClientSession:
        if self.session is None or self.session.closed:
            headers = {
                "User-Agent": (
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/120.0.0.0 Safari/537.36"
                ),
                "Accept": "application/json, text/html, */*",
                "Accept-Language": "ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7",
            }
            self.session = aiohttp.ClientSession(
                headers=headers,
                timeout=aiohttp.ClientTimeout(total=settings.request_timeout),
                cookie_jar=aiohttp.CookieJar(),
            )
        return self.session


    async def _request(self, method: str, url: str, proxy: Optional[str] = None, **kwargs) -> str:
        session = await self._get_session()
        last_error = None

        for attempt in range(settings.max_retries):
            try:
                async with session.request(method, url, proxy=proxy, **kwargs) as resp:
                    self._cookie_jar = resp.cookies
                    if resp.status == 200:
                        return await resp.text()
                    if resp.status in (429, 503):
                        wait = 2 ** (attempt + 1)
                        await asyncio.sleep(wait)
                        continue
                    resp.raise_for_status()
            except (aiohttp.ClientError, asyncio.TimeoutError) as e:
                last_error = e
                if attempt < settings.max_retries - 1:
                    await asyncio.sleep(2 ** (attempt + 1))
                continue

        raise last_error or Exception("Request failed after retries")

    async def _request_formdata(
        self,
        url: str,
        data: dict,
        proxy: Optional[str] = None,
    ) -> str:
        """Send POST request with multipart form-data using aiohttp FormData."""
        session = await self._get_session()
        last_error = None

        form = aiohttp.FormData()
        for key, val in data.items():
            form.add_field(key, val)

        for attempt in range(settings.max_retries):
            try:
                async with session.post(url, data=form, proxy=proxy) as resp:
                    self._cookie_jar = resp.cookies
                    if resp.status == 200:
                        return await resp.text()
                    if resp.status in (429, 503):
                        wait = 2 ** (attempt + 1)
                        await asyncio.sleep(wait)
                        continue
                    resp_text = await resp.text()
                    logger.error("Form data request failed: %s %s", resp.status, resp_text[:500])
                    resp.raise_for_status()
            except (aiohttp.ClientError, asyncio.TimeoutError) as e:
                last_error = e
                if attempt < settings.max_retries - 1:
                    await asyncio.sleep(2 ** (attempt + 1))
                continue

        raise last_error or Exception("Form data request failed after retries")

    def _get_data_json(self, data_json: dict, key_data) -> dict | None:
        data_common = data_json.get(key_data, None)

        if data_common is None:
            return None

        return data_common.get("data", None)

    async def _get_result_task(self, search_id: str, key_data: str, proxy: Optional[str] = None) -> list[dict] | None:
        if self.session is None:
            return None
        start_pause = 2
        data = {
            "id": search_id,
            "method": "get-response",
        }
        for attempt in range(settings.max_retries):
            time.sleep(start_pause ** (attempt + 1))
            try:
                result = await self._request_formdata(
                    self.BASE_URL + "/search-proc.json",
                    data=data,
                    proxy=proxy,
                )
                if result is None:
                    if attempt == settings.max_retries:
                        return None
                    continue

                result_json = json.loads(result)

                if result_json is None:
                    continue

                res = self._get_data_json(result_json, key_data)

                return res if res is not None else None

            except Exception as err:
                logger.error("Get result task error 'id': %s, 'error': %s", search_id, err)
                continue

        return None

    async def search_directors(self, search_string: str, proxy: Optional[str] = None) -> list[dict]:
        """
        Поиск руководителя происходит в 2 этапа:
        1) POST form-data на /search-proc.json с mode=search-upr-uchr,
           queryUpr=ФИО, uprType1=1 → возвращает {"id": "...", "captchaRequired": false}. Получаем предположительно id таски по поиску данных.
        2) POST form-data to /search-proc.json с полученным id=<id>, method=get-response → возвращает  уже результат поиска
        """

        data = {
            "mode": "search-upr-uchr",
            "queryUpr": search_string,
            "uprType1": "1",
        }

        result = await self._request_formdata(
            self.BASE_URL + "/search-proc.json",
            data=data,
            proxy=proxy,
        )

        try:
            stage1_result = json.loads(result)
        except json.JSONDecodeError as e:
            logger.error("Failed to parse stage1 response: %s", result[:200])
            raise Exception(f"Stage parse directors error: {e}") from e

        search_id = stage1_result.get("id")

        if not search_id:
            logger.error("Stage parse directors response missing 'id': %s", result[:500])
            raise Exception(f"Stage parse directors response missing 'id': {result[:500]}")

        captcha_required = stage1_result.get("captchaRequired", False)
        if captcha_required:
            logger.warning("Captcha required for search: %s", search_string)

        res_stage1_data = await self._get_result_task(search_id, "upr", proxy)

        if res_stage1_data is None:
            return []

        res_data = self._prepare_data(res_stage1_data, {"name": "name", "inn": "inn"})

        return res_data

    async def get_person_organizations(self, text: str, token: str, proxy: Optional[str] = None) -> list[dict]:
        """
        Поиск организаций руководителя происходит в 2 этапа:
        1) POST form-data на /search-proc.json с mode=search-ul,
           queryUpr=ФИО, uprType1=1 → возвращает {"id": "...", "captchaRequired": false}. Получаем предположительно id таски по поиску данных.
        2) POST form-data to /search-proc.json с полученным id=<id>, method=get-response → возвращает  уже результат поиска
        """

        data = {
            "mode": "search-ul",
            "queryUl": text,
            "token": token,
            "uprType1": "1",
        }

        result = await self._request_formdata(
            self.BASE_URL + "/search-proc.json",
            data=data,
            proxy=proxy,
        )

        try:
            stage1_result = json.loads(result)
        except json.JSONDecodeError as e:
            logger.error("Failed to parse stage organizations response: %s", result[:200])
            raise Exception(f"Stage parse organizations error: {e}") from e

        search_id = stage1_result.get("id")
        if not search_id:
            logger.error("Stage organizations response missing 'id': %s", result[:500])
            raise Exception(f"Stage organizations response missing 'id': {result[:500]}")

        captcha_required = stage1_result.get("captchaRequired", False)
        if captcha_required:
            logger.warning("Captcha required for search: %s", text)

        res_stage1_data = await self._get_result_task(search_id, "ul", proxy)

        if res_stage1_data is None:
            return []
        res_data = self._prepare_data(res_stage1_data, {"name": "namec"})


        return res_data

    def _prepare_data(self, data: list[dict], list_keys: dict) -> list[dict]:
        """
        Преобразует список словарей, переименовывая поля
        Новые поля будут в начале, остальные - после них
        """
        if not data:
            return []

        result = []

        for person_data in data:
            new_data = {}

            for new_key, old_key in list_keys.items():
                if old_key in person_data:
                    new_data[new_key] = person_data[old_key]

            old_keys = set(list_keys.values())
            for key, value in person_data.items():
                if key not in old_keys:
                    new_data[key] = value

            result.append(new_data)

        return result


    async def close(self):
        if self.session and not self.session.closed:
            await self.session.close()
