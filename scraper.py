import logging
import time
from datetime import datetime

import pandas as pd
from jobspy import scrape_jobs

from config import (
    COUNTRY_INDEED,
    HOURS_OLD,
    LOCATIONS,
    RESULTS_PER_SEARCH,
    SEARCH_TERMS,
    SITES,
)

logger = logging.getLogger(__name__)


def fetch_all_jobs() -> pd.DataFrame:
    """Scrape job listings from LinkedIn and Indeed for all search term + location combos."""
    all_jobs = []

    for search_term in SEARCH_TERMS:
        for location in LOCATIONS:
            logger.info(f"Scraping '{search_term}' in '{location}'...")
            try:
                jobs = scrape_jobs(
                    site_name=SITES,
                    search_term=search_term,
                    location=location,
                    results_wanted=RESULTS_PER_SEARCH,
                    hours_old=HOURS_OLD,
                    country_indeed=COUNTRY_INDEED,
                    linkedin_fetch_description=False,
                    verbose=0,
                )
                if not jobs.empty:
                    jobs["search_term"] = search_term
                    jobs["date_scraped"] = datetime.now().strftime("%Y-%m-%d %H:%M")
                    all_jobs.append(jobs)
                    logger.info(f"  Found {len(jobs)} jobs")
                else:
                    logger.info("  No jobs found")
            except Exception as e:
                logger.warning(f"  Error scraping '{search_term}' in '{location}': {e}")

            # Rate limit between calls
            time.sleep(3)

    if not all_jobs:
        return pd.DataFrame()

    combined = pd.concat(all_jobs, ignore_index=True)
    logger.info(f"Total job listings scraped: {len(combined)}")
    return combined
