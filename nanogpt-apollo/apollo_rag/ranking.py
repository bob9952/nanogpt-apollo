"""Lexical scoring and reciprocal rank fusion for existing Chroma collections."""

from collections import Counter, defaultdict
from math import log1p

RANKERS = ("dense", "hybrid", "routed")


def reciprocal_rank_fusion(*rankings):
    scores = {}
    for ranking in rankings:
        for rank, identifier in enumerate(ranking, 1):
            scores[identifier] = scores.get(identifier, 0.0) + 1 / (60 + rank)
    return scores


class BM25Index:
    """Precomputed inverted BM25 index for fast repeated queries over a corpus."""

    def __init__(self, documents: dict[str, list[str]]):
        self.doc_count = len(documents)
        self.postings: dict[str, list[tuple[str, int]]] = defaultdict(list)
        self.length_weights: dict[str, float] = {}
        self.doc_term_sets: dict[str, frozenset[str]] = {}

        if not documents:
            self.average_length = 0.0
            return

        total_length = sum(map(len, documents.values()))
        self.average_length = total_length / self.doc_count
        if self.average_length == 0.0:
            return

        for identifier, terms in documents.items():
            counts = Counter(terms)
            self.doc_term_sets[identifier] = frozenset(counts)
            self.length_weights[identifier] = 1.2 * (0.25 + 0.75 * len(terms) / self.average_length)
            for term, tf in counts.items():
                self.postings[term].append((identifier, tf))

    def score(self, query_terms) -> dict[str, float]:
        if not self.doc_count or self.average_length == 0.0 or not query_terms:
            return {}
        scores: dict[str, float] = {}
        doc_count = self.doc_count
        length_weights = self.length_weights
        for term in sorted(set(query_terms)):
            plist = self.postings.get(term)
            if not plist:
                continue
            idf = log1p((doc_count - len(plist) + 0.5) / (len(plist) + 0.5))
            weight_k = idf * 2.2
            for identifier, tf in plist:
                scores[identifier] = scores.get(identifier, 0.0) + weight_k * tf / (tf + length_weights[identifier])
        return scores


def bm25(documents, query_terms):
    """Score a collection of token lists using document frequency and length."""
    if isinstance(documents, BM25Index):
        return documents.score(query_terms)
    if not documents or not query_terms:
        return {}
    return BM25Index(documents).score(query_terms)
