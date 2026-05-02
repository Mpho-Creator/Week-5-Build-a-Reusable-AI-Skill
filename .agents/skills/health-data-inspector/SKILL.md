---
name: health-data-inspector
description: Inspects uploaded CSV or XLS health data files to identify columns, validate structure, flag missing values and formatting issues, and determine whether the data likely originates from WHO GHO, IHME GBD, or an unknown source. Use when a user uploads a health dataset and wants to know what it contains, whether it is well-formed, and whether it is compatible with WHO/IHME comparison workflows.
---

## When to use this skill
- A user uploads a CSV or XLS file containing health data
- A user asks "what's in this file?", "is this data clean?", or "can I compare this to WHO/IHME data?"
- A user wants to know if their dataset is structured correctly before analysis

## When NOT to use this skill
- The file is not tabular (e.g. PDF, Word doc, plain text narrative)
- The user wants full data visualization or statistical analysis — this skill only inspects and reports
- The user wants to query WHO GHO or IHME GBD directly — this skill works on uploaded files only

## Expected inputs
- A CSV or XLS file uploaded by the user
- The file should contain health indicator data with some combination of: location, year, indicator name, value, source, sex, age group

## Steps
1. Run `scripts/health_inspect.py` on the uploaded file
2. The script will output a structured JSON report
3. Interpret the JSON report and summarize findings in plain English
4. Flag any critical issues (missing required columns, all-null fields, unrecognized structure)
5. State whether the file appears to be WHO GHO, IHME GBD, or unknown format
6. Recommend next steps (e.g. rename columns, fill missing values, ready for comparison)

## Expected output format
A plain-English inspection summary including:
- Detected columns and their inferred types
- Row and column counts
- Missing value counts per column
- Likely data source (WHO GHO / IHME GBD / unknown)
- List of issues found
- Recommended next steps

## Limitations
- Cannot parse PDFs or unstructured text files
- Source detection is heuristic-based and may be wrong for custom or hybrid datasets
- Does not validate the accuracy of the values themselves, only structure and format