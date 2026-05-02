#!/usr/bin/env python3
"""
health-data-inspector: inspect.py
Inspects a CSV or XLS health data file and outputs a structured JSON report.
"""

import sys
import json
import os

try:
    import pandas as pd
except ImportError:
    print(json.dumps({"error": "pandas is not installed. Run: pip install pandas openpyxl"}))
    sys.exit(1)

# --- Source detection heuristics ---
WHO_COLUMNS = {"gho_code", "gho_display", "region_code", "country", "year", "numeric"}
IHME_COLUMNS = {"measure_name", "location_name", "cause_name", "metric_name", "val", "upper", "lower"}

def detect_source(columns):
    cols = {c.strip().lower() for c in columns}
    who_score = len(cols & WHO_COLUMNS)
    ihme_score = len(cols & IHME_COLUMNS)
    if who_score >= 2 and who_score > ihme_score:
        return "WHO GHO"
    elif ihme_score >= 2 and ihme_score > who_score:
        return "IHME GBD"
    else:
        return "Unknown"

def infer_type(series):
    if pd.api.types.is_numeric_dtype(series):
        return "numeric"
    try:
        pd.to_datetime(series.dropna().head(10))
        return "date"
    except Exception:
        pass
    return "text"

def inspect_file(filepath):
    ext = os.path.splitext(filepath)[1].lower()

    # Load file
    try:
        if ext == ".csv":
            df = pd.read_csv(filepath)
        elif ext in [".xls", ".xlsx"]:
            df = pd.read_excel(filepath)
        else:
            return {"error": f"Unsupported file type: {ext}. Only CSV and XLS/XLSX are supported."}
    except Exception as e:
        return {"error": f"Could not read file: {str(e)}"}

    # Basic stats
    num_rows, num_cols = df.shape
    columns = list(df.columns)

    # Column details
    column_report = []
    for col in columns:
        series = df[col]
        missing = int(series.isna().sum())
        missing_pct = round((missing / num_rows) * 100, 1) if num_rows > 0 else 0
        column_report.append({
            "name": col,
            "inferred_type": infer_type(series),
            "missing_count": missing,
            "missing_pct": missing_pct,
            "sample_values": [str(v) for v in series.dropna().head(3).tolist()]
        })

    # Issues
    issues = []
    for col in column_report:
        if col["missing_pct"] > 50:
            issues.append(f"Column '{col['name']}' is more than 50% missing ({col['missing_pct']}%)")
    if num_rows == 0:
        issues.append("File has no data rows.")
    if num_cols < 2:
        issues.append("File has fewer than 2 columns — may not be valid health data.")

    # Duplicate check
    duplicate_rows = int(df.duplicated().sum())
    if duplicate_rows > 0:
        issues.append(f"{duplicate_rows} duplicate row(s) detected.")

    # Source detection
    likely_source = detect_source(columns)

    # Compatibility note
    if likely_source == "Unknown":
        compatibility = "Column names do not match WHO GHO or IHME GBD conventions. Manual mapping may be required before comparison."
    else:
        compatibility = f"File appears compatible with {likely_source} comparison workflows."

    return {
        "file": os.path.basename(filepath),
        "rows": num_rows,
        "columns": num_cols,
        "likely_source": likely_source,
        "compatibility_note": compatibility,
        "column_details": column_report,
        "issues": issues if issues else ["No major issues detected."]
    }

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(json.dumps({"error": "No file path provided. Usage: python inspect.py <path_to_file>"}))
        sys.exit(1)

    filepath = sys.argv[1]

    if not os.path.exists(filepath):
        print(json.dumps({"error": f"File not found: {filepath}"}))
        sys.exit(1)

    report = inspect_file(filepath)
    print(json.dumps(report, indent=2))
