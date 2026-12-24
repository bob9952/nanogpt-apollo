"""Typed state schema for the Apollo LangGraph RAG orchestration pipeline."""

from typing import TypedDict


class ApolloGraphState(TypedDict, total=False):
    query: str
    ver: str | None
    thread_id: str | None
    history: list[dict[str, str]]
    standalone_query: str
    search_query: str
    expanded_terms: list[str]
    subqueries: tuple[str, ...]
    entities: dict[str, list[str]]
    route: str
    results: list[dict]
    search_focuses: tuple[str, ...]
    retrieval_seconds: float
    grade: str
    grade_reason: str
    retries: int
    llm_calls: int
    trace: list[str]
    status: dict
