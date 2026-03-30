# Andhra Pradesh Admission Data Standardized Scripts

This folder contains a modularized version of the Andhra Pradesh admission data processing pipeline. Each dataset (MBBS, BDS, Ayush for CQ, MQ, and AIQ) has been split into three distinct steps for better maintainability and clarity.

## Directory Structure

- **1\_Extraction/**: Contains scripts that extract raw data from PDFs and save them as `.xlsx` files. These scripts handle the coordinate-based word extraction and header detection.
- **2\_Cleaning/**: Contains scripts that read the raw `.xlsx` files, parse the `allotment_details` column into structured fields (college\_code, course, region, etc.), and standardize column names.
- **3\_JSON\_Conversion/**: Contains scripts that take the cleaned `.xlsx` data, group it to find `highest_rank` and `lowest_rank`, and export the final result as a standardized `.json` file.

## How to Run

### Run All
To process all datasets in the pipeline:
```bash
python run_all.py
```

### Run Individually
You can also run any specific step for a particular dataset. For example:
```bash
python 1_Extraction/extract_MBBS_CQ_R1.py
python 2_Cleaning/clean_MBBS_CQ_R1.py
python 3_JSON_Conversion/convert_MBBS_CQ_R1.py
```

## Dataset Naming Convention
The scripts follow a consistent naming pattern: `{Course}_{Type}_{Round}`
- **Course**: `MBBS`, `BDS`, `Ayush`
- **Type**: `CQ` (Competent Quota), `MQ` (Management Quota), `AIQ` (All India Quota)
- **Round**: `R1`, `R2`, `R3`

## Maintenance
- **College Mapping**: The `COLLEGE_MAPPING` is defined inside each extraction script. If a new college is added, update it in the relevant `extract_*.py` file.
- **Parsing Logic**: The parsing logic for `allotment_details` is specific to the quota type (CQ, MQ, AIQ) and is handled in the `clean_*.py` scripts.
