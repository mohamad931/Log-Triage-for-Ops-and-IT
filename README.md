# Log Triage for Ops and IT

A lightweight Python (customtkinter) desktop tool for scanning log files, extracting key details (IPs, emails, phone numbers, and error lines), and exporting clean DOCX, TEXT, CSV and JSON results.

## What’s New in This Update

- Faster workflow: Built as a separate update focused on everyday log triage rather than one-off scripts.
- It can read and extract data from CSV, JSON, DOCX, TEXT/LOG files.
- It works so fast and without freezing when processing large files or folders because I use threading and ThreadPoolExecuter.
- Structured output: Exports extracted findings directly to DOCX, TEXT, CSV and JSON.
- Easy execution: Run via Python or grab the standalone build from Releases.

## Run

```bash
pip install -r requirements.txt
python Log_Triage.py
```
