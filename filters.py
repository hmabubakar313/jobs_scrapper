import logging

import pandas as pd

from config import ALLOWED_CITIES, RELEVANT_KEYWORDS

logger = logging.getLogger(__name__)


def filter_jobs(df: pd.DataFrame) -> pd.DataFrame:
    """Filter jobs by location and title relevance."""
    if df.empty:
        return df

    before = len(df)

    # 1. Location filter — keep jobs in allowed cities or marked remote
    def location_ok(row):
        loc = str(row.get("location", "")).lower()
        if any(city in loc for city in ALLOWED_CITIES):
            return True
        # Keep remote jobs regardless of location
        if row.get("is_remote") is True:
            return True
        return False

    df = df[df.apply(location_ok, axis=1)]
    after_loc = len(df)
    removed_loc = before - after_loc
    if removed_loc:
        logger.info(f"Location filter removed {removed_loc} jobs outside allowed cities")

    # 2. Title filter — must contain at least one relevant keyword
    def title_ok(title):
        title_lower = str(title).lower()
        return any(kw in title_lower for kw in RELEVANT_KEYWORDS)

    df = df[df["title"].apply(title_ok)]
    after_title = len(df)
    removed_title = after_loc - after_title
    if removed_title:
        logger.info(f"Title filter removed {removed_title} irrelevant job titles")

    logger.info(f"After filtering: {after_title} jobs kept (from {before})")
    return df.reset_index(drop=True)
