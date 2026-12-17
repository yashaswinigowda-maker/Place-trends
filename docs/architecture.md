# PlaceTrends – System Architecture

This document describes the system architecture for **PlaceTrends**, derived from [problemStatement.md](file:///c:/Users/Yashaswini/Place%20trends/docs/problemStatement.md). The architecture is split into two distinct pipelines:

1. **Offline Ingestion Pipeline** – Prepares, cleans, chunks, embeds, and indexes the college placement dataset into a persistent local ChromaDB vector store.
2. **Online Retrieval & Serving Pipeline** – Serves the lightweight Streamlit application on Render's free tier (512 MB RAM), combining deterministic Pandas analytics, ChromaDB semantic retrieval, strict guardrails, and Groq free-tier LLM synthesis.

---

## High-Level System Overview

```mermaid
flowchart LR
    subgraph Offline["Offline Ingestion (Local / Build Time)"]
        PDF["Raw Placement PDFs<br/>(data/*.pdf)"] --> CSV["Prepared CSV / Excel<br/>+ Data Dictionary"]
        CSV --> Clean["Pandas Cleaning &<br/>Standardization"]
        Clean --> Parquet["Cleaned Dataset<br/>(Processed CSV/Parquet)"]
        Clean --> Chunk["Record Chunking +<br/>Metadata Tagging"]
        Chunk --> Embed["FastEmbed<br/>(BAAI/bge-small-en-v1.5)"]
        Embed --> Chroma["Persistent ChromaDB<br/>(Committed to Repo)"]
    end

    subgraph Online["Online Retrieval & Serving (Render 512 MB RAM)"]
        User["User Query & Filters<br/>(Streamlit UI)"] --> Guard["Input Validation &<br/>Prompt Injection Guard"]
        Guard --> Router["Query Parser &<br/>Metadata Extractor"]
        Router --> Stats["Deterministic Pandas<br/>Calculations"]
        Router --> Search["ChromaDB Semantic Search<br/>+ Metadata Filtering"]
        Parquet --> Stats
        Chroma --> Search
        Stats --> Check["Evidence & Sufficiency<br/>Check"]
        Search --> Check
        Check --> LLM["Groq Free-Tier LLM<br/>(Grounded Synthesis)"]
        LLM --> UI["Streamlit Results:<br/>Charts, Tables & Insights"]
    end
```

---

## 1. Offline Ingestion Pipeline

The offline ingestion pipeline runs locally before deployment. Its goal is to transform the raw placement records into a clean, deterministic analytical dataset and a pre-indexed ChromaDB vector store that can be committed to GitHub and used as-is on Render (avoiding heavy ingestion work within the 512 MB RAM limit).

```mermaid
flowchart TD
    A["Source PDFs in data/<br/>(2022–23 to 2025–26)"] --> B["Prepared CSV / Excel Workbook<br/>+ Data Dictionary Sheet"]
    B --> C["Inspect Sheets & Columns<br/>(Read Data Dictionary)"]
    C --> D["Data Cleaning (Pandas / NumPy)<br/>- Handle missing values<br/>- Deduplicate records<br/>- Standardize Years, Branches, Companies"]
    D --> E["Save Clean Processed Dataset<br/>(Single Source of Truth for Stats)"]
    D --> F["Create Retrieval Chunks<br/>Preserve Metadata:<br/>academic_year, branch, company"]
    F --> G["Generate Embeddings<br/>FastEmbed (BAAI/bge-small-en-v1.5 ONNX)"]
    G --> H["Store in Local Persistent ChromaDB<br/>(Committed for Deployment)"]
```

### Key Offline Components
- **Source Data (`data/`):** Four academic years (`2022–23`, `2023–24`, `2024–25`, `2025–26`). Available department values are read from `data/processed/processed_placements.csv`; do not constrain the dashboard to an assumed list of five engineering branches.
- **Data Cleaning & Standardization:**
  - Read the Data Dictionary first to map column meanings accurately.
  - Standardize academic year formats, branch codes (`CSE`, `IT`, `ECE`, `EEE`, `MECH`), and company names.
  - Handle missing values explicitly without treating them as valid placement records.
- **Chunking & Metadata:**
  - Each chunk represents placement records with attached metadata (`academic_year`, `branch`, `company`) so online queries can filter precisely.
- **Vector Indexing:**
  - Embeddings are generated using **FastEmbed** (`BAAI/bge-small-en-v1.5`, ONNX) and persisted to a local **ChromaDB** directory.

---

## 2. Online Retrieval & Serving Pipeline

The online pipeline runs inside a **Streamlit** web service on Render's free tier (`0.0.0.0:$PORT`, 512 MB RAM limit). To stay within memory limits, the FastEmbed model is lazy-loaded on the first request, and the pre-built ChromaDB database is loaded directly from disk.

```mermaid
flowchart TD
    U["User Input<br/>(Natural Language + UI Filters)"] --> V["Guardrail Layer 1:<br/>- Validate Year, Branch, Company<br/>- Detect Off-Topic Queries<br/>- Block Prompt Injection"]
    V -->|Invalid / Off-Topic| W["Display Warning /<br/>Refusal Message"]
    V -->|Valid| P["Query & Filter Parser<br/>Extract Year, Branch, Company,<br/>Analysis Type"]

    P --> D1["Deterministic Pandas Engine<br/>- Year-wise trends<br/>- Branch-wise comparison<br/>- Top 10 / Continuous / New recruiters"]
    P --> D2["Lazy-Load FastEmbed<br/>(First Request Only)"]
    D2 --> D3["ChromaDB Retrieval<br/>Semantic Search +<br/>Metadata Filtering"]

    D1 --> E["Evidence & Sufficiency Gate<br/>Verify non-empty records &<br/>valid sample size"]
    D3 --> E

    E -->|Insufficient Data| F["Return Explicit Warning:<br/>Insufficient data / No forced winner"]
    E -->|Sufficient Evidence| G["Groq Free-Tier LLM<br/>Synthesize insights strictly from<br/>retrieved records + Pandas stats"]
    G --> H["Streamlit UI Output<br/>- KPI Cards & Interactive Charts<br/>- Comparison Tables & Evidence<br/>- Follow-up Chat Context"]
```

### Key Online Components
- **Guardrails & Validation:**
  - Validates requested academic years, branches, and companies against the dataset.
  - Blocks prompt injection attempts and off-topic questions outside college placement analytics.
  - Enforces **No Forced Winner** and **Insufficient Data** warnings when evidence is lacking.
- **Dual Retrieval & Analytics Path:**
  - **Deterministic Pandas Engine:** Computes exact counts, rankings (Top 10 recruiters), continuous recruiters (all 4 years), and new recruiters (`2025–26`) so no numbers are ever hallucinated by the LLM.
  - **ChromaDB Semantic Search:** Retrieves relevant placement context using metadata filters (`academic_year`, `branch`, `company`).
- **LLM Integration (Groq Free Tier):**
  - Receives only the verified Pandas statistics and retrieved ChromaDB records as context.
  - Generates clear, evidence-backed analytical summaries and answers follow-up questions.
- **Streamlit UI:**
  - Displays the welcome banner, filters, example prompts, KPI cards, interactive charts, supporting dataset tables, follow-up chat box, and required footer.
