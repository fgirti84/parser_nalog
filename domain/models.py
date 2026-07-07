from dataclasses import dataclass, field
from typing import Optional


@dataclass
class SearchRequest:
    search_string: str


@dataclass
class SearchResponse:
    success: bool
    error: Optional[str]
    duration: float
    collect_time: str
    total: int
    entities: list[dict] = field(default_factory=list)


@dataclass
class SearchStatusResponse:
    success: bool
    error: Optional[str]
    duration: float
    collect_time: str
    total: int
