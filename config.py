from pathlib import Path

# Job titles to search for
SEARCH_TERMS = [
    "Backend Developer",
    "Django Developer",
    "Full Stack Developer",
    "Python Developer",
    "Web Developer",
    "Software Engineer",
]

# Locations to search in
LOCATIONS = [
    "Lahore, Pakistan",
    "Islamabad, Pakistan",
    "Rawalpindi, Pakistan",
]

# Post-scrape location filter — only keep jobs in these cities
ALLOWED_CITIES = ["lahore", "islamabad", "rawalpindi"]

# Post-scrape title filter — job title must contain at least one keyword
RELEVANT_KEYWORDS = [
    "backend", "back end", "back-end",
    "full stack", "fullstack", "full-stack",
    "django", "python", "flask", "fastapi",
    "web developer", "web dev",
    "software engineer", "software developer",
    "react", "next.js", "nextjs",
]

# Platforms to scrape
SITES = ["linkedin", "indeed"]

# Number of results per search combo (per site)
RESULTS_PER_SEARCH = 20

# Only fetch jobs posted in the last N hours
HOURS_OLD = 24

# Indeed country setting
COUNTRY_INDEED = "Pakistan"

# Output paths
OUTPUT_DIR = Path(__file__).parent / "data"
OUTPUT_FILE = OUTPUT_DIR / "jobs.xlsx"

# Columns to export in the XLSX (in order)
EXPORT_COLUMNS = [
    "date_scraped",
    "site",
    "title",
    "company",
    "location",
    "job_url",
    "date_posted",
    "job_type",
    "is_remote",
    "description",
    "search_term",
]
