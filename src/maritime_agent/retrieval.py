from functools import lru_cache
from pathlib import Path

from sklearn.feature_extraction.text import (
    TfidfVectorizer,
)

from sklearn.metrics.pairwise import (
    cosine_similarity,
)

from langchain_core.tools import tool

from langchain_text_splitters import (
    RecursiveCharacterTextSplitter,
)


ROOT = Path(__file__).resolve().parents[2]

DOCUMENTS = [
    "economic-decision-intelligence.md",
    "limitations.md",
    "mathematical-formulation.md",
    "predictive-intelligence.md",
    "reproducibility.md",
    "stochastic-intelligence.md",
    "verification-report.md",
]


class ResearchIndex:

    def __init__(self, docs_dir=None):

        directory = (
            ROOT / "docs"
            if docs_dir is None
            else Path(docs_dir)
        )

        splitter = RecursiveCharacterTextSplitter(
            chunk_size=900,
            chunk_overlap=120,
        )

        self.chunks = []

        for name in DOCUMENTS:

            path = directory / name

            if not path.is_file():
                raise FileNotFoundError(path)

            text = path.read_text(
                encoding="utf-8"
            )

            for i, chunk in enumerate(
                splitter.split_text(text)
            ):

                self.chunks.append({
                    "source": f"docs/{name}",
                    "chunk_id": f"{name}:{i + 1}",
                    "text": chunk,
                })

        if not self.chunks:
            raise ValueError("Empty research corpus")

        self.vectorizer = TfidfVectorizer(
            ngram_range=(1, 2),
            stop_words="english",
            sublinear_tf=True,
        )

        self.matrix = (
            self.vectorizer.fit_transform([
                item["text"]
                for item in self.chunks
            ])
        )

    def search(self, query, top_k=4):

        if not isinstance(query, str):
            raise ValueError("Invalid query")

        if not query.strip():
            raise ValueError("Empty query")

        if not 1 <= top_k <= 10:
            raise ValueError("Invalid top_k")

        vector = self.vectorizer.transform(
            [query]
        )

        scores = cosine_similarity(
            vector,
            self.matrix,
        )[0]

        order = scores.argsort()[::-1]

        return [
            {
                **self.chunks[i],
                "similarity": float(scores[i]),
            }
            for i in order[:top_k]
            if scores[i] > 0
        ]


@lru_cache(maxsize=1)
def research_index():

    return ResearchIndex()


@tool
def retrieve_research_evidence(
    query: str,
    top_k: int = 4,
) -> dict:
    """Retrieve supporting evidence and limitations
    from the approved local research documentation.
    """

    matches = research_index().search(
        query,
        top_k,
    )

    return {
        "query": query,
        "evidence": matches,
        "status": (
            "retrieved"
            if matches
            else "no_matching_evidence"
        ),
        "method": "TF-IDF cosine similarity",
    }
