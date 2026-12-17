"""Phase 4: Metadata-filtered ChromaDB retrieval + deterministic Pandas analytics (No LLM)."""

from __future__ import annotations

import re
from pathlib import Path
from threading import Lock
import chromadb
from fastembed import TextEmbedding
import pandas as pd

MODEL_NAME = "BAAI/bge-small-en-v1.5"
COLLECTION_NAME = "placetrends_placements"
ALL_YEARS = ["2022–23", "2023–24", "2024–25", "2025–26"]
LATEST_YEAR = "2025–26"

BRANCH_ALIASES = {
    "computer science and engineering": "CSE",
    "computer science": "CSE",
    "cse": "CSE",
    "information science and engineering": "ISE",
    "information science": "ISE",
    "information technology": "ISE",
    "ise": "ISE",
    "it": "ISE",
    "electronics and communication engineering": "ECE",
    "electronics and communication": "ECE",
    "ece": "ECE",
    "electrical and electronics engineering": "EEE",
    "eee": "EEE",
    "mechanical engineering": "MECH",
    "mechanical": "MECH",
    "mech": "MECH",
    "civil engineering": "CIVIL",
    "civil": "CIVIL",
    "mba": "MBA",
    "mca": "MCA",
    "bca": "BCA",
    "ai": "AI",
    "ds": "DS",
    "csbs": "CSBS",
}

_EMBEDDER: TextEmbedding | None = None
_COLLECTION = None
_DF: pd.DataFrame | None = None
_DF_PATH: Path | None = None
_EMBEDDER_LOCK = Lock()
_COLLECTION_LOCK = Lock()


def _base_dir() -> Path:
    return Path(__file__).resolve().parent.parent


def get_embedder() -> TextEmbedding:
    """Lazy-load FastEmbed on first request to keep startup RAM low on Render."""
    global _EMBEDDER
    if _EMBEDDER is None:
        with _EMBEDDER_LOCK:
            if _EMBEDDER is None:
                import os

                cache_dir = os.getenv("FASTEMBED_CACHE_PATH")
                _EMBEDDER = (
                    TextEmbedding(model_name=MODEL_NAME, cache_dir=cache_dir)
                    if cache_dir
                    else TextEmbedding(model_name=MODEL_NAME)
                )
    return _EMBEDDER


def get_collection(chroma_dir: Path | None = None):
    """Load persistent ChromaDB collection, rebuilding from committed chunks if missing on ephemeral disk."""
    global _COLLECTION
    if _COLLECTION is None:
        with _COLLECTION_LOCK:
            if _COLLECTION is None:
                path = chroma_dir or (_base_dir() / "data" / "chroma")
                client = chromadb.PersistentClient(path=str(path))
                existing = [c.name for c in client.list_collections()]
                if COLLECTION_NAME not in existing:
                    chunks_path = _base_dir() / "data" / "processed" / "placement_chunks.jsonl"
                    if not chunks_path.exists():
                        raise FileNotFoundError(
                            f"Chroma collection '{COLLECTION_NAME}' missing and chunks file not found: {chunks_path}"
                        )
                    try:
                        from src.build_vector_db import build_chroma_db
                    except ImportError:
                        from build_vector_db import build_chroma_db

                    build_chroma_db(chunks_path, path, reset=True)
                    client = chromadb.PersistentClient(path=str(path))
                _COLLECTION = client.get_collection(name=COLLECTION_NAME)
    return _COLLECTION


def get_dataframe(processed_csv: Path | None = None) -> pd.DataFrame:
    global _DF, _DF_PATH
    csv_path = Path(processed_csv or (_base_dir() / "data" / "processed" / "processed_placements.csv")).resolve()
    if not csv_path.is_file():
        raise FileNotFoundError(f"Processed placement dataset was not found: {csv_path}")

    if _DF is None or _DF_PATH != csv_path:
        df = pd.read_csv(csv_path)
        df.columns = df.columns.astype(str).str.strip()
        required_columns = {"academic_year", "student_name", "branch", "company_name"}
        missing_columns = required_columns.difference(df.columns)
        if missing_columns:
            raise ValueError(
                f"Processed placement dataset is missing required columns: {', '.join(sorted(missing_columns))}"
            )

        for column in df.select_dtypes(include=["object", "string"]).columns:
            df[column] = df[column].map(lambda value: value.strip() if isinstance(value, str) else value)
        year = df["academic_year"].astype("string").str.strip()
        df["academic_year"] = year.str.replace(r"\s*[-–—]\s*", "–", regex=True)
        _DF = df
        _DF_PATH = csv_path
    return _DF


def _normalize_filter_value(value: str | None, column: str) -> str | None:
    if value is None:
        return None
    normalized = str(value).strip()
    if not normalized or normalized.casefold() == "all":
        return None
    if column == "academic_year":
        normalized = re.sub(r"\s*[-–—]\s*", "–", normalized)
    return normalized


def _matches_filter(values: pd.Series, value: str, column: str) -> pd.Series:
    expected = value.casefold()
    actual = values.astype("string").str.strip()
    if column == "academic_year":
        actual = actual.str.replace(r"\s*[-–—]\s*", "–", regex=True)
    return actual.str.casefold() == expected


def filter_placements(
    df: pd.DataFrame, filters: dict[str, str | None]
) -> tuple[pd.DataFrame, dict]:
    """Apply active filters in order and return record counts and available values."""
    column_names = {
        "academic_year": "academic_year",
        "branch": "branch",
        "company_name": "company_name",
    }
    missing_columns = set(column_names.values()).difference(df.columns)
    if missing_columns:
        raise ValueError(f"Placement dataframe is missing filter columns: {', '.join(sorted(missing_columns))}")

    selected = {
        key: _normalize_filter_value(filters.get(key), column)
        for key, column in column_names.items()
    }
    available_values = {
        key: sorted(df[column].dropna().astype(str).str.strip().loc[lambda values: values.ne("")].unique().tolist())
        for key, column in column_names.items()
    }

    filtered = df.copy()
    diagnostics = {
        "records_loaded": int(len(df)),
        "records_before_filtering": int(len(filtered)),
        "selected_filters": {key: value or "ALL" for key, value in selected.items()},
        "available_values": available_values,
    }
    for key in ("academic_year", "branch", "company_name"):
        value = selected[key]
        if value is not None:
            filtered = filtered[_matches_filter(filtered[column_names[key]], value, column_names[key])]
        diagnostics[f"after_{key}_filtering"] = int(len(filtered))
    diagnostics["final_records"] = int(len(filtered))
    return filtered, diagnostics


def parse_query_filters(
    query: str,
    df: pd.DataFrame,
    ui_year: str | None = None,
    ui_branch: str | None = None,
    ui_company: str | None = None,
) -> dict[str, str | None]:
    """Extract academic_year, branch, and company_name deterministically from query and UI filters."""
    q_norm = query.replace("-", "–").lower()

    year = _normalize_filter_value(ui_year, "academic_year")
    if year is None:
        for y in ALL_YEARS:
            if y in q_norm:
                year = y
                break

    branch = _normalize_filter_value(ui_branch, "branch")
    if branch is None:
        # Match longer aliases first, then word-boundary short codes
        for alias in sorted(BRANCH_ALIASES.keys(), key=len, reverse=True):
            if re.search(rf"\b{re.escape(alias)}\b", q_norm):
                branch = BRANCH_ALIASES[alias]
                break

    company = _normalize_filter_value(ui_company, "company_name")
    if company is None:
        known_companies = sorted(df["company_name"].dropna().unique().tolist(), key=len, reverse=True)
        for comp in known_companies:
            if len(comp) >= 3 and re.search(rf"\b{re.escape(comp.lower())}\b", q_norm):
                company = comp
                break

    return {"academic_year": year, "branch": branch, "company_name": company}


def build_chroma_where(filters: dict[str, str | None]) -> dict | None:
    """Build ChromaDB metadata filter dictionary."""
    clauses: list[dict] = []
    if filters.get("academic_year"):
        clauses.append({"academic_year": filters["academic_year"]})
    if filters.get("branch"):
        clauses.append({"branch": filters["branch"]})
    if filters.get("company_name"):
        clauses.append({"company_name": filters["company_name"]})

    if not clauses:
        return None
    if len(clauses) == 1:
        return clauses[0]
    return {"$and": clauses}


def compute_pandas_stats(df: pd.DataFrame, filters: dict[str, str | None]) -> dict:
    """Compute exact placement statistics from processed_placements.csv."""
    filtered, _ = filter_placements(df, filters)

    if filtered.empty:
        return {
            "total_placements": 0,
            "unique_companies": 0,
            "by_year": {},
            "by_branch": {},
            "top_10_recruiters": {},
            "continuous_recruiters": [],
            "new_recruiters_2025_26": [],
        }

    valid_comp = filtered[filtered["company_name"].notna()]
    top_10 = valid_comp["company_name"].value_counts().head(10).to_dict()
    by_year = filtered["academic_year"].value_counts().sort_index().to_dict()
    by_branch = filtered["branch"].fillna("Unknown").value_counts().to_dict()

    # Continuous & new recruiters computed across full dataset (or branch-filtered)
    branch = _normalize_filter_value(filters.get("branch"), "branch")
    scope = df if branch is None else df[_matches_filter(df["branch"], branch, "branch")]
    comp_years = scope[scope["company_name"].notna()].groupby("company_name")["academic_year"].apply(set)
    continuous = sorted([c for c, yrs in comp_years.items() if set(ALL_YEARS).issubset(yrs)])
    new_latest = sorted([c for c, yrs in comp_years.items() if yrs == {LATEST_YEAR}])

    return {
        "total_placements": int(len(filtered)),
        "unique_companies": int(valid_comp["company_name"].nunique()),
        "by_year": by_year,
        "by_branch": by_branch,
        "top_10_recruiters": top_10,
        "continuous_recruiters": continuous,
        "new_recruiters_2025_26": new_latest,
    }


def retrieve(
    query: str,
    ui_year: str | None = None,
    ui_branch: str | None = None,
    ui_company: str | None = None,
    top_k: int = 5,
    min_similarity: float = 0.45,
) -> dict:
    """Run metadata-filtered ChromaDB search + deterministic Pandas stats."""
    df = get_dataframe()
    filters = parse_query_filters(query, df, ui_year=ui_year, ui_branch=ui_branch, ui_company=ui_company)
    stats = compute_pandas_stats(df, filters)

    if any(filters.values()) and stats["total_placements"] == 0:
        return {
            "matched": False,
            "message": f"No matching placement records found for filters: {filters}.",
            "filters": filters,
            "stats": stats,
            "results": [],
        }

    embedder = get_embedder()
    collection = get_collection()
    query_vec = next(embedder.embed([query])).tolist()
    where = build_chroma_where(filters)

    raw = collection.query(
        query_embeddings=[query_vec],
        n_results=top_k,
        where=where,
        include=["documents", "metadatas", "distances"],
    )

    docs = raw["documents"][0] if raw["documents"] else []
    metas = raw["metadatas"][0] if raw["metadatas"] else []
    dists = raw["distances"][0] if raw["distances"] else []
    ids = raw["ids"][0] if raw["ids"] else []

    results = []
    for cid, doc, meta, dist in zip(ids, docs, metas, dists):
        score = round(1.0 - float(dist), 4)
        results.append(
            {
                "chunk_id": cid,
                "score": score,
                "distance": round(float(dist), 4),
                "metadata": meta,
                "document": doc,
            }
        )

    if not results or (not any(filters.values()) and max(r["score"] for r in results) < min_similarity):
        return {
            "matched": False,
            "message": "Nothing matched in the placement dataset for your query.",
            "filters": filters,
            "stats": {"total_placements": 0},
            "results": results,
        }

    return {
        "matched": True,
        "message": "OK",
        "filters": filters,
        "stats": stats,
        "results": results,
    }


if __name__ == "__main__":
    test_questions = [
        "Which company recruited the most students in 2024–25?",
        "How many CSE students were placed in IBM across all years?",
        "Which companies recruited continuously across all four years for ECE?",
    ]

    for idx, q in enumerate(test_questions, start=1):
        print(f"\n=== TEST QUESTION {idx}: {q} ===")
        out = retrieve(q, top_k=5)
        print(f"Matched: {out['matched']} | Filters: {out['filters']}")
        print(f"Deterministic Total Placements: {out['stats'].get('total_placements')} | Top 3 Recruiters: {list(out['stats'].get('top_10_recruiters', {}).items())[:3]}")
        print("Top 5 ChromaDB Results:")
        for rank, r in enumerate(out["results"], start=1):
            first_line = r["document"].splitlines()[0]
            print(f"  {rank}. score={r['score']:.4f} (dist={r['distance']:.4f}) | {r['chunk_id']} | {first_line}")
