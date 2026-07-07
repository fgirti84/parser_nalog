import json

import pytest
from infrastructure.parser import NalogParserClient
from tests.test_data import SAMPLE_STAGE2_STR, SAMPLE_ORG_JSON


def test_parse_directors():
    client = NalogParserClient()
    json_data = json.loads(SAMPLE_STAGE2_STR)
    result = client._get_data_json(json_data, "upr")

    assert len(result) == 2
    assert result[0]["name"] == "ИВАНОВ ИВАН ИВАНОВИЧ"
    assert result[0]["inn"] == "111111111111"
    assert result[0]["ul_cnt"] == "2"
    assert result[0]["type"] == "3"
    assert result[0]["token"] == "69FDE3C59866276777C4BD7930B58558416F7CBD6CFD55408356"

    assert result[1]["name"] == "ИВАНОВ ПЕТР СЕРГЕЕВИЧ"
    assert result[1]["inn"] == "222222222222"
    assert result[1]["ul_cnt"] == "1"
    assert result[1]["type"] == "2"
    assert result[1]["token"] == "1F75348D95A8E26FE711F6E45577A255C9473EA56B4E"



def test_parse_organizations():
    client = NalogParserClient()
    json_data = json.loads(SAMPLE_ORG_JSON)
    result = client._get_data_json(json_data, "ul")
    result = client._prepare_data(result, {"name": "namec"})

    assert len(result) == 2
    assert result[0]["name"] == "ООО \"КС\""
    assert result[0]["periodcode"] == "12"
    assert result[0]["pr_liq"] == "0"
    assert result[0]["okved2name"] == "Деятельность по предоставлению прочих вспомогательных услуг для бизнеса, не включенная в другие группировки"
    assert result[0]["okopf12"] == "12300"
    assert result[0]["yearcode"] == "2025"
    assert result[0]["regionname"] == "НОВОСИБИРСКАЯ ОБЛАСТЬ"

    assert result[1]["name"] == "ООО \"КС1\""
    assert result[1]["periodcode"] == "10"
    assert result[1]["pr_liq"] == "1"
    assert result[1]["okved2name"] == "Деятельность"
    assert result[1]["okopf12"] == "12301"
    assert result[1]["yearcode"] == "2024"
    assert result[1]["regionname"] == "НОВОСИБИРСКАЯ ОБЛАСТЬ"


def test_parse_search_v2_empty():
    client = NalogParserClient()
    json_data = json.loads("{}")
    result = client._get_data_json(json_data, "upr")
    assert result is None