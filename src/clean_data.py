"""Phase 1 (Step 2): Clean and standardize extracted placement data and save to data/processed/."""

from __future__ import annotations

import re
from pathlib import Path
import pandas as pd

DEPARTMENT_MAP = {
    "cse": "CSE",
    "computer science and engineering": "CSE",
    "computer science & engineering": "CSE",
    "cse-ai": "CSE-AI",
    "ise": "ISE",
    "information science and engineering": "ISE",
    "information and science engineering": "ISE",
    "information technology": "IT",
    "it": "IT",
    "ece": "ECE",
    "ec": "ECE",
    "electronics and communication engineering": "ECE",
    "electronics and communication engineerin": "ECE",
    "electronics and comnmunication engineering": "ECE",
    "eee": "EEE",
    "electrical and electronics engineering": "EEE",
    "mech": "MECH",
    "mechanical": "MECH",
    "mechanical engineering": "MECH",
    "mechanicalengineering": "MECH",
    "civil": "CIVIL",
    "ciil": "CIVIL",
    "cv": "CIVIL",
    "civil engineering": "CIVIL",
    "ai": "AI",
    "al": "AI",
    "ds": "DS",
    "csbs": "CSBS",
    "mba": "MBA",
    "mba 26": "MBA",
    "mba - 26": "MBA",
    "mba-26": "MBA",
    "mca": "MCA",
    "mca 26": "MCA",
    "mca - 26": "MCA",
    "mca-26": "MCA",
    "bca": "BCA",
}

COMPANY_NORMALIZATION = {
    "aarbeestructures": "Aarbee Structures",
    "aarbee structures": "Aarbee Structures",
    "aarbee structures pvt ltd": "Aarbee Structures",
    "ethnus": "Ethnus",
    "anasol counsultancy services": "Anasol Consultancy Services",
    "anasol consultancy services": "Anasol Consultancy Services",
    "emmveeenergypvtltd": "Emmvee Energy Pvt Ltd",
    "emmvee energy pvt ltd": "Emmvee Energy Pvt Ltd",
    "nexusindiapvtltd": "Nexus India Pvt Ltd",
    "nexus india pvt ltd": "Nexus India Pvt Ltd",
    "rinex technologies": "Rinex Technologies",
    "juego studios": "Juego Studios",
    "teachnook": "Teachnook",
    "equalizercm": "EqualizeRCM",
    "dhee coding": "Dhee Coding",
    "codeyoung": "Codeyoung",
    "ibm": "IBM",
    "tcs ninja": "TCS Ninja",
    "tcs digital": "TCS Digital",
    "tcs - digital": "TCS Digital",
    "hexaware": "Hexaware",
    "iopex": "iOPEX",
    "skillumni": "Skillumni",
    "smg ventures": "SMG Ventures",
    "dyashin technosoft pvt ltd": "Dyashin Technosoft Pvt Ltd",
    "cgs": "CGS",
    "l&t": "L&T",
    "hyhaus": "Hyhaus",
    "emplay": "Emplay",
}

NOISE_PATTERN = re.compile(
    r"(placement\s*officer|placem[a-z]*\s*off|principal|ppincibal|pncipal|wincipa|arintipal|"
    r"\bhod\b|naguvanah|belawad|maharaja|xnrteue|jupaina|^department$|^company\s*name$|^student\s*name$)",
    re.IGNORECASE,
)


def fix_sl_and_name(row: pd.Series) -> tuple[str, str]:
    sl = "" if pd.isna(row["sl_no"]) else str(row["sl_no"]).strip()
    name = "" if pd.isna(row["student_name"]) else str(row["student_name"]).strip()

    if not name and sl:
        # e.g. "27 Sudeep V" -> sl="27", name="Sudeep V"
        m = re.match(r"^(\d{1,4})\s+(.+)$", sl)
        if m:
            return m.group(1).strip(), m.group(2).strip()
        # Purely alphabetic name that landed in sl_no column
        if not sl.isdigit():
            return "", sl
    return sl, name


def standardize_branch(dept: object) -> str | None:
    if pd.isna(dept):
        return None
    raw = re.sub(r"\s+", " ", str(dept)).strip()
    if not raw or raw.lower() in {"nan", "none", "ltd.", "limited", "department"}:
        return None
    key = raw.lower()
    if key in DEPARTMENT_MAP:
        return DEPARTMENT_MAP[key]
    # Fallback prefix matching for minor OCR artifacts
    for k, v in DEPARTMENT_MAP.items():
        if key == k or key.startswith(k + " "):
            return v
    return raw.upper() if len(raw) <= 6 else raw


def standardize_company(comp: object) -> str | None:
    if pd.isna(comp):
        return None
    raw = re.sub(r"\s+", " ", str(comp)).strip()
    if not raw or raw.lower() in {"nan", "none", "company name", "company"}:
        return None
    key = raw.lower()
    if key in COMPANY_NORMALIZATION:
        return COMPANY_NORMALIZATION[key]
    return raw


def clean_placements(raw_csv: Path, out_csv: Path) -> pd.DataFrame:
    df = pd.read_csv(raw_csv)

    # 1. Recover student_name if it shifted into sl_no
    fixed = df.apply(fix_sl_and_name, axis=1)
    df["sl_no"] = [f[0] if f[0] else None for f in fixed]
    df["student_name"] = [f[1] if f[1] else None for f in fixed]

    # 2. Remove footer / signature / repeated-header noise rows
    def is_noise(row: pd.Series) -> bool:
        for col in ("student_name", "department", "company_name"):
            val = row[col]
            if pd.notna(val) and NOISE_PATTERN.search(str(val)):
                return True
        return False

    df = df[~df.apply(is_noise, axis=1)].copy()

    # 3. Standardize academic_year, branch, and company_name
    df["academic_year"] = (
        df["academic_year"]
        .astype(str)
        .str.strip()
        .str.replace("-", "–", regex=False)
    )
    df["department_raw"] = df["department"].where(df["department"].notna(), None)
    df["branch"] = df["department"].apply(standardize_branch)
    df["company_name"] = df["company_name"].apply(standardize_company)
    df["student_name"] = df["student_name"].apply(
        lambda x: re.sub(r"\s+", " ", str(x)).strip() if pd.notna(x) and str(x).strip() else None
    )

    # 4. Drop rows missing essential placement identity (must have student_name AND at least branch or company_name)
    df = df[df["student_name"].notna() & (df["branch"].notna() | df["company_name"].notna())].copy()

    # 5. Deduplicate exact duplicate placement records
    df = df.drop_duplicates(subset=["academic_year", "student_name", "branch", "company_name"], keep="first").copy()

    # 6. Select and order final columns
    df = df[
        [
            "academic_year",
            "student_name",
            "branch",
            "company_name",
            "department_raw",
            "source_file",
            "page_number",
        ]
    ].reset_index(drop=True)

    out_csv.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out_csv, index=False, encoding="utf-8-sig")
    return df


if __name__ == "__main__":
    base = Path(__file__).resolve().parent.parent
    raw_path = base / "data" / "processed" / "raw_extracted_placements.csv"
    out_path = base / "data" / "processed" / "processed_placements.csv"
    cleaned = clean_placements(raw_path, out_path)
    print(f"Cleaned row count: {len(cleaned)}")
    print("\nCounts by academic_year:")
    print(cleaned["academic_year"].value_counts().sort_index())
    print("\nCounts by branch:")
    print(cleaned["branch"].value_counts(dropna=False))
    print("\nNull counts:")
    print(cleaned.isna().sum())
    print("\nSample 5 rows:")
    print(cleaned.head(5).to_string())
