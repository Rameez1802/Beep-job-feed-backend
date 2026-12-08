"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json
import re
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}

def load(path="data/jobs.json"):
    with open(path) as f:
        return json.load(f)

def normalize_city(city):
    c = " ".join(city.strip().lower().split())
    return CITY_ALIASES.get(c, c.title())

def min_years(experience):
    """Smallest number of years a post accepts."""
    e = experience.lower()

    if "fresher" in e or "intern" in e:
        return 0

    nums = re.findall(r"\d+", e)

    return min(map(int, nums)) if nums else None

def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job["experience"])
    return y is not None and y <= 1


def normalize_url(url):
    if not url:
        return ""

    parts = urlsplit(url.strip())

    tracking_params = {
        "fbclid", "gclid", "mc_cid", "mc_eid"
    }

    query = [
        (key, value)
        for key, value in parse_qsl(parts.query)
        if not key.lower().startswith("utm_")
        and key.lower() not in tracking_params
    ]

    return urlunsplit((
        parts.scheme.lower(),
        parts.netloc.lower(),
        parts.path.rstrip("/") or "/",
        urlencode(sorted(query)),
        ""
    ))



def dedupe(jobs):
    """Remove duplicate jobs regardless of text casing or URL tracking parameters."""

    seen = set()
    out = []

    for job in jobs:
        key = (
            job["company"].strip().casefold(),
            job["title"].strip().casefold(),
            normalize_city(job["city"]).casefold()
        )

        if key not in seen:
            seen.add(key)
            out.append(job)

    return out


def fresher_feed(jobs):
    return [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs) if is_fresher(j)]

def search(jobs, city=None, role_contains=None, fresher_only=True):
    """
    Search jobs by city and role.

    Args:
        jobs: List of job dictionaries.
        city: Optional city filter.
        role_contains: Optional keyword to search in job titles.
        fresher_only: If True, return only fresher-friendly jobs.

    Returns:
        Matching jobs sorted by newest first.
    """

    results = fresher_feed(jobs) if fresher_only else [
        dict(job, city=normalize_city(job["city"]))
        for job in dedupe(jobs)
    ]

    if city:
        target_city = normalize_city(city).casefold()
        results = [
            job for job in results
            if job["city"].casefold() == target_city
        ]

    if role_contains:
        keyword = role_contains.strip().casefold()
        results = [
            job for job in results
            if keyword in job["title"].casefold()
        ]

    results.sort(
        key=lambda job: job.get("posted_on", ""),
        reverse=True
    )

    return results