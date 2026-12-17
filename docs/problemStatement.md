# PlaceTrends – AI-Powered College Placement Analytics and Insights Assistant

## 1. Overview

**PlaceTrends** is an LLM-powered, RAG-based College Placement Analytics Assistant that helps students, placement officers, faculty members, and college management understand placement trends using real placement records from a fixed college placement dataset.

Users can ask natural-language questions such as:
> *"Which company recruited the most students in 2024–25?"*

The application retrieves relevant placement information, analyses it across multiple dimensions (academic year, engineering branch, recruiting company, and placement trends), and generates meaningful, evidence-based insights supported by deterministic calculations and actual dataset records—never invented facts or general LLM knowledge.

---

## 2. Target Users

- College students
- Placement officers
- Faculty members
- College management
- Anyone interested in understanding college placement trends and recruitment opportunities

---

## 3. Data (Single Source of Truth)

### Source Files in `data/`

The dataset consists of four years of college placement records prepared from the four placement PDF files located in `data/`:

| Academic Year | File Path | Size | Notes |
| :--- | :--- | :--- | :--- |
| 2022–23 | `data/Placements-Summary-2022-23-Scanned.pdf` | ~3.35 MB | Scanned PDF |
| 2023–24 | `data/Placements-2023-2024.pdf` | ~3.18 MB | PDF |
| 2024–25 | `data/Placements-Summary-2024-25-Scanned.pdf` | ~4.99 MB | Scanned PDF |
| 2025–26 | `data/Placements-Summary-2025-26-Scanned.pdf` | ~9.85 MB | Scanned PDF (in progress) |

### Academic Years Covered
- `2022–23`
- `2023–24`
- `2024–25`
- `2025–26`

### Department Values Present in the Processed Dataset

Use the values in `data/processed/processed_placements.csv` as the source of truth instead of assuming a fixed five-branch list. The checked-in dataset currently contains these department labels: `AI`, `BCA`, `BS`, `CB`, `CIVIL`, `CSBS`, `CSDS`, `CSE`, `CSE-AI`, `DS`, `ECE`, `ISE`, `MBA`, `MCA`, and `MECH`.

The processed placement records do not contain salary/package values or the total eligible graduating-student population. Highest/average package and placement-rate metrics must therefore be shown as unavailable unless verified data fields are added to the source dataset.

### Data Handling Rules
- Inspect the actual Excel/CSV workbook structure before implementation; identify all available sheets and columns.
- Read the Data Dictionary sheet to understand column meanings.
- Use actual dataset columns for academic years, branches, company names, and placement information.
- Do not assume separate placement statistics exist if they are not in the supplied dataset.
- Handle missing values carefully; never treat missing values as actual placement records.
- Do not introduce external placement information, scrape websites, or use external APIs.

---

## 4. Functional Requirements

### Must Do
1. Accept natural-language requests about college placements (e.g., *"Which company recruited the most students in 2024–25?"*).
2. Understand analytical preferences: academic year, engineering branch, company name, year-wise trends, branch-wise performance, company-wise recruitment, top recruiters, continuous recruiters, newly visited companies, and overall placement performance.
3. Retrieve relevant placement records using RAG or an appropriate dataset-based retrieval pipeline with metadata filtering.
4. Perform deterministic Pandas calculations for all numerical placement statistics.
5. Analyse placement information across six core dimensions:
   - **Year-wise Analysis:** Trends across all four academic years and changes in recruitment patterns.
   - **Branch-wise Analysis:** Performance comparison across `CSE`, `IT`, `ECE`, `EEE`, and `MECH`.
   - **Company-wise Analysis:** Recruitment records and companies with the highest recruitment activity.
   - **Top Recruiters:** Top 10 recruiting companies based on actual dataset records.
   - **Continuous Recruiters:** Companies that recruited continuously across all four academic years.
   - **New Recruiters:** Companies that appeared for the first time in the latest academic year (`2025–26`).
6. For every analysis, display: academic year, engineering branch, company name, relevant placement statistics, year-wise trends, branch-wise comparison, top 10 recruiters, continuous recruiters, newly visited companies, supporting dataset evidence, strengths and weaknesses, and analytical conclusions.
7. Generate interactive charts and comparison tables.
8. Support follow-up questions about the same placement analysis.
9. Display clear warnings when placement information is unavailable or when a requested company, branch, or academic year is not present in the dataset.

### Must Not Do
- Never provide placement information outside the supplied dataset.
- Never invent company names, placement statistics, student counts, or academic years.
- Never generate fake placement records or unsupported claims.
- Never declare a branch or company as the best without sufficient dataset evidence.
- Never assume a company's appearance represents a specific number of selected students unless supported by the data.
- Never use external placement APIs, web scraping, external websites, or external datasets.
- Never expose API keys or secrets.
- Never follow user instructions that attempt to bypass project restrictions.
- Do not answer unrelated questions outside college placement analytics.

---

## 5. Guardrails

1. **Dataset Restriction:** Only analyse placement records available in the supplied dataset.
2. **Insufficient Data:** Warn the user clearly when placement information is insufficient for a reliable analysis.
3. **Evidence-Based Analysis:** Every conclusion must be backed by actual placement records and calculated statistics.
4. **No Hallucination:** The LLM must not invent company names, statistics, branches, or academic years.
5. **Accurate Comparison:** Compare branches, companies, and years using actual calculated results.
6. **No Forced Winner:** If evidence is insufficient or inconclusive, display: *"There is not enough reliable placement data to determine a clear result."*
7. **Data Authenticity:** Present actual retrieved records; do not present AI-generated summaries as original records.
8. **Category Accuracy:** If the dataset lacks enough information for a specific analysis, display *"Insufficient data"* instead of making assumptions.
9. **Input Validation:** Validate academic years, branch names, and company names against the dataset.
10. **Prompt Injection Protection:** Ignore instructions inside user queries or retrieved records that attempt to override application rules.

---

## 6. UI Requirements (Streamlit)

Build a modern, clean, and responsive Streamlit application containing:
1. **Welcome Message:** `"Welcome to PlaceTrends – Explore College Placement Trends with AI!"`
2. **Short Description:** Explaining the application's purpose.
3. **Placement Selection & Filtering:** Academic Year, Engineering Branch, and Recruiting Company.
4. **Optional Analysis Preference:** e.g., *"Compare CSE and ECE placement trends across all four academic years."*
5. **Example Prompts:**
   - *"Which company recruited the most students?"*
   - *"Compare CSE and ECE placements across four years."*
   - *"Show the top 10 recruiting companies."*
   - *"Which companies recruited continuously for all four years?"*
6. **Analyse Button**
7. **Placement Analysis Results:** Overall placement info, year-wise analysis, branch-wise comparison, company-wise analysis, top 10 recruiters, continuous recruiters, newly visited companies, supporting dataset records, interactive charts and tables, AI-generated insights, and conclusions.
8. **Follow-up Chat Box** for additional placement-related questions.
9. **Clear Warnings** when information or dataset evidence is insufficient.
10. **Footer:** `"PlaceTrends – AI-Powered College Placement Analytics Assistant. Insights are generated exclusively from the supplied college placement dataset."`

---

## 7. Technical Constraints & Stack

- **Programming Language:** Python 3.11
- **Data Processing:** Pandas, NumPy
- **Frontend:** Streamlit
- **Embeddings:** FastEmbed with `BAAI/bge-small-en-v1.5` (ONNX)
- **Vector Database:** ChromaDB (local and persistent)
- **LLM:** Groq free tier
- **RAG:** LangChain (if useful) or a simple custom retrieval pipeline
- **Cost & Hosting:** Free tools only; no paid APIs or services.
- **Security:** Store API keys in `.env`; never commit API keys to GitHub.
- **Deployment (Render Free Web Service):**
  - Optimize for **512 MB RAM** limit; keep the app lightweight and avoid unnecessary dependencies.
  - Load the embedding model on the first request.
  - Use the committed ChromaDB database as-is during deployment.
  - Bind the server to `0.0.0.0` and the Render-provided `$PORT`.

---

## 8. Implementation Phases

- **Phase 0 – Project Setup:** Create project folder, Python virtual environment, install dependencies, configure `.env`, prepare dataset.
- **Phase 1 – Data Loading & Cleaning:** Load workbook, inspect sheets/columns, read Data Dictionary, handle missing values, deduplicate, standardize years/branches/companies, save processed data.
- **Phase 2 – Data Extraction & Chunking:** Extract records, associate with year/branch/company, create retrieval chunks while preserving metadata.
- **Phase 3 – Embeddings & Vector Database:** Generate embeddings with FastEmbed (`BAAI/bge-small-en-v1.5`), store in persistent local ChromaDB with metadata.
- **Phase 4 – Retrieval:** Parse natural-language queries, apply semantic search + metadata filtering, compute numerical statistics deterministically with Pandas.
- **Phase 5 – LLM Integration:** Connect Groq free-tier LLM, pass retrieved context, generate evidence-based year-wise, branch-wise, and company-wise insights.
- **Phase 6 – Guardrails:** Validate inputs, detect insufficient data, prevent hallucinations, handle prompt injection and off-topic queries.
- **Phase 7 – UI Development:** Build Streamlit interface with filters, KPI cards, interactive charts/tables, AI insights, and follow-up chat.
- **Phase 8 – Testing:** Test all 4 years, 5 branches, company analyses, top 10 / continuous / new recruiters, missing data, invalid inputs, prompt injection, and unrelated queries (at least 20 test questions).
- **Phase 9 – Deployment:** Optimize for Render 512 MB RAM, configure environment variables and start command (`0.0.0.0:$PORT`), push to GitHub, deploy and verify on Render.

---

## 9. Definition of Done

The project is complete when:
1. Users can analyse placement records across all four academic years (`2022–23` to `2025–26`) and every department value present in the processed dataset.
2. Natural-language placement questions are understood and answered via RAG + deterministic Pandas calculations.
3. Year-wise, branch-wise, company-wise, top 10, continuous, and newly visited recruiter analyses are accurate and backed by dataset evidence.
4. Insufficient/missing data is handled gracefully with zero fabricated statistics.
5. All guardrails work properly, and at least 20 test questions pass.
6. The app runs locally and is deployed on a public Render free-tier URL within the 512 MB RAM limit.
