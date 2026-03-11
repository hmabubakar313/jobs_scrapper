import logging
from pathlib import Path
from urllib.parse import urlparse

import pandas as pd
from openpyxl import load_workbook

logger = logging.getLogger(__name__)


def _normalize_url(url: str) -> str:
    """Strip query params from URL for consistent comparison."""
    if not url or not isinstance(url, str):
        return ""
    try:
        parsed = urlparse(url)
        return f"{parsed.scheme}://{parsed.netloc}{parsed.path}".rstrip("/")
    except Exception:
        return url


def load_existing_urls(filepath: Path) -> set:
    """Load all job_url values from existing XLSX file."""
    if not filepath.exists():
        return set()

    try:
        wb = load_workbook(filepath, read_only=True)
        ws = wb.active

        # Find the job_url column index
        headers = [cell.value for cell in next(ws.iter_rows(min_row=1, max_row=1))]
        if "job_url" not in headers:
            wb.close()
            return set()

        url_col = headers.index("job_url")
        urls = set()
        for row in ws.iter_rows(min_row=2):
            val = row[url_col].value
            if val:
                urls.add(_normalize_url(str(val)))

        wb.close()
        logger.info(f"Loaded {len(urls)} existing URLs from {filepath}")
        return urls

    except Exception as e:
        logger.warning(f"Error reading existing XLSX: {e}")
        return set()


def deduplicate(new_jobs: pd.DataFrame, existing_urls: set) -> pd.DataFrame:
    """Remove duplicates within the batch and against existing data."""
    if new_jobs.empty:
        return new_jobs

    # Normalize URLs in the new batch
    new_jobs = new_jobs.copy()
    new_jobs["_normalized_url"] = new_jobs["job_url"].apply(
        lambda x: _normalize_url(str(x)) if pd.notna(x) else ""
    )

    # Drop rows with no URL
    new_jobs = new_jobs[new_jobs["_normalized_url"] != ""]

    # Remove duplicates within this batch
    before = len(new_jobs)
    new_jobs = new_jobs.drop_duplicates(subset=["_normalized_url"], keep="first")
    dupes_internal = before - len(new_jobs)
    if dupes_internal:
        logger.info(f"Removed {dupes_internal} duplicates within batch")

    # Remove jobs already in the XLSX
    if existing_urls:
        mask = ~new_jobs["_normalized_url"].isin(existing_urls)
        dupes_existing = (~mask).sum()
        new_jobs = new_jobs[mask]
        if dupes_existing:
            logger.info(f"Removed {dupes_existing} jobs already in XLSX")

    # Clean up temp column
    new_jobs = new_jobs.drop(columns=["_normalized_url"])
    return new_jobs.reset_index(drop=True)
