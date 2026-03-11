import logging
from pathlib import Path

import pandas as pd
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font
from openpyxl.utils import get_column_letter

from config import EXPORT_COLUMNS

logger = logging.getLogger(__name__)


def append_to_xlsx(new_jobs: pd.DataFrame, filepath: Path):
    """Append new jobs to the XLSX file, creating it if it doesn't exist."""
    if new_jobs.empty:
        logger.info("No new jobs to write.")
        return

    # Ensure output directory exists
    filepath.parent.mkdir(parents=True, exist_ok=True)

    # Select and order columns, filling missing ones with empty string
    for col in EXPORT_COLUMNS:
        if col not in new_jobs.columns:
            new_jobs[col] = ""
    df = new_jobs[EXPORT_COLUMNS]

    if filepath.exists():
        # Append to existing file
        wb = load_workbook(filepath)
        ws = wb.active
        for _, row in df.iterrows():
            ws.append([_cell_value(row[col]) for col in EXPORT_COLUMNS])
        wb.save(filepath)
        logger.info(f"Appended {len(df)} rows to {filepath}")
    else:
        # Create new file
        wb = Workbook()
        ws = wb.active
        ws.title = "Jobs"

        # Write header
        ws.append(EXPORT_COLUMNS)
        _format_header(ws)

        # Write data
        for _, row in df.iterrows():
            ws.append([_cell_value(row[col]) for col in EXPORT_COLUMNS])

        # Auto-fit column widths
        _auto_width(ws)

        # Add auto-filter
        ws.auto_filter.ref = ws.dimensions

        wb.save(filepath)
        logger.info(f"Created {filepath} with {len(df)} rows")


def _cell_value(val):
    """Convert a value to something XLSX-friendly."""
    if pd.isna(val):
        return ""
    if isinstance(val, bool):
        return "Yes" if val else "No"
    return str(val)


def _format_header(ws):
    """Bold the header row."""
    for cell in ws[1]:
        cell.font = Font(bold=True)


def _auto_width(ws):
    """Set column widths based on header length + padding."""
    for i, col_name in enumerate(EXPORT_COLUMNS, 1):
        width = max(len(col_name) + 4, 15)
        # Cap description column
        if col_name == "description":
            width = 50
        elif col_name == "job_url":
            width = 45
        ws.column_dimensions[get_column_letter(i)].width = width
