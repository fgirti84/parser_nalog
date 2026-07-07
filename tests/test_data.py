import json

SAMPLE_STAGE1_RESPONSE = """
{
    "id": "82219e71-f599-4624-bd8c-f011659f0658",
    "captchaRequired": false
}
"""

SAMPLE_STAGE2_STR = """
{
    "upr": {
        "data": [
            {
                "ul_cnt": "2",
                "kind": "upr",
                "inn": "111111111111",
                "name": "ИВАНОВ ИВАН ИВАНОВИЧ",
                "type": "3",
                "token": "69FDE3C59866276777C4BD7930B58558416F7CBD6CFD55408356"
            },
            {
                "ul_cnt": "1",
                "kind": "upr",
                "inn": "222222222222",
                "name": "ИВАНОВ ПЕТР СЕРГЕЕВИЧ",
                "type": "2",
                "token": "1F75348D95A8E26FE711F6E45577A255C9473EA56B4E"
            }
        ]
    }
}
"""

SAMPLE_ORG_JSON = """
{
    "ul": {
        "data": [
            {
                "periodcode": "12",
                "namec": "ООО \\"КС\\"",
                "pr_liq": "0",
                "okved2name": "Деятельность по предоставлению прочих вспомогательных услуг для бизнеса, не включенная в другие группировки",
                "okopf12": "12300",
                "yearcode": "2025",
                "regionname": "НОВОСИБИРСКАЯ ОБЛАСТЬ"
            },
            {
                "periodcode": "10",
                "namec": "ООО \\"КС1\\"",
                "pr_liq": "1",
                "okved2name": "Деятельность",
                "okopf12": "12301",
                "yearcode": "2024",
                "regionname": "НОВОСИБИРСКАЯ ОБЛАСТЬ"
            }
        ]
    }
}
"""


SAMPLE_PERSONS = json.loads(SAMPLE_STAGE2_STR)["upr"]["data"]
SAMPLE_ORGANIZATIONS = json.loads(SAMPLE_ORG_JSON)["ul"]["data"]
