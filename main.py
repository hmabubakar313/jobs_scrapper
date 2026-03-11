import logging
import sys

from config import OUTPUT_FILE
from dedup import deduplicate, load_existing_urls
from exporter import append_to_xlsx
from filters import filter_jobs
from scraper import fetch_all_jobs


def main():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    logger = logging.getLogger(__name__)

    # Step 1: Scrape job listings from LinkedIn & Indeed (public APIs, no login)
    logger.info("=== Starting job scraper ===")
    all_jobs = fetch_all_jobs()

    if all_jobs.empty:
        logger.warning("No jobs fetched. Exiting.")
        sys.exit(1)

    logger.info(f"Total scraped: {len(all_jobs)} jobs")

    # Step 2: Filter by location and title relevance
    all_jobs = filter_jobs(all_jobs)
    if all_jobs.empty:
        logger.warning("No relevant jobs after filtering. Exiting.")
        sys.exit(0)

    # Step 3: Deduplicate against existing XLSX
    existing_urls = load_existing_urls(OUTPUT_FILE)
    unique_jobs = deduplicate(all_jobs, existing_urls)
    logger.info(f"New unique jobs: {len(unique_jobs)}")

    if unique_jobs.empty:
        logger.info("No new jobs to add. Done.")
        sys.exit(0)

    # Step 4: Append to XLSX
    append_to_xlsx(unique_jobs, OUTPUT_FILE)
    logger.info(f"Done! {len(unique_jobs)} new jobs added to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
