# health-data-inspector

A reusable Claude Code skill that inspects uploaded CSV or XLS health data files, validates their structure, flags missing values, and detects whether the data originates from WHO GHO or IHME GBD.

## What it does

- Detects columns and infers their types (numeric, text, date)
- Reports row and column counts
- Flags missing values per column with percentages
- Identifies likely data source: **WHO GHO**, **IHME GBD**, or **Unknown**
- Lists structural issues (empty columns, blank rows, whitespace-only cells)
- Recommends next steps before analysis or comparison workflows

## How it works

The skill is defined in `.agents/skills/health-data-inspector/SKILL.md`. When invoked, Claude runs `scripts/health_inspect.py` on the uploaded file. The script handles all deterministic parsing and validation using pandas, outputs a structured JSON report, and Claude interprets that report into a plain-English summary.

## Usage

Upload a `.csv` or `.xlsx` health data file and ask:

> "Please read `.agents/skills/health-data-inspector/SKILL.md` and use that skill to inspect `your_file.csv`."

## Supported file types

| Format | Supported |
|---|---|
| `.csv` | Yes |
| `.xls` / `.xlsx` | Yes |
| `.txt`, `.pdf`, `.docx` | No — skill will decline |

## Test cases

| File | Result |
|---|---|
| `test_data_who.csv` | Clean WHO GHO data, 5 rows, minor missing confidence intervals for one row |
| `test_data_messy.csv` | WHO GHO format detected, 5 critical issues flagged — core value columns entirely empty |
| `test_data_wrong.txt` | Correctly declined — plain text narrative is outside the skill's scope |

## Project structure

```
.agents/skills/health-data-inspector/
  SKILL.md                  # Skill definition and instructions
  scripts/
    health_inspect.py       # Parsing, validation, and source detection logic
README.md                   # This file
test_data_who.csv           # Clean WHO GHO test file
test_data_messy.csv         # Messy test file with missing values
test_data_wrong.txt         # Non-tabular file used to verify graceful decline
```

## Requirements

- Python 3.10+
- `pandas` (`pip install pandas openpyxl`)

## Demo

Video walkthrough: https://youtu.be/u0FxrOPAfpQ
