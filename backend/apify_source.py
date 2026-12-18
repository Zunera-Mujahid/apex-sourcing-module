
import os
import requests
from dotenv import load_dotenv
from fastapi import APIRouter, Form, HTTPException

load_dotenv()

router = APIRouter()

APIFY_API_TOKEN = os.getenv("APIFY_API_TOKEN")

ACTOR_ID = "automly~linkedin-people-search-scraper"

APIFY_RUN_URL = (
    f"https://api.apify.com/v2/acts/{ACTOR_ID}"
    "/run-sync-get-dataset-items"
)


def search_candidates(
    job_titles,
    locations,
    max_results=10,
    keywords=None
):
    if not APIFY_API_TOKEN:
        raise RuntimeError("APIFY_API_TOKEN .env mein configure nahi hai.")

    if not job_titles or not locations:
        raise ValueError("Job title aur location required hain.")

    if not 1 <= max_results <= 50:
        raise ValueError("Results 1 se 50 ke darmiyan hone chahiye.")

    actor_input = {
        "jobTitles": job_titles,
        "locations": locations,
        "maxResults": max_results,
        "maxResultsPerSearch": max_results,
        "fullProfiles": True
    }

    if keywords:
        actor_input["keywords"] = keywords

    headers = {
        "Authorization": f"Bearer {APIFY_API_TOKEN}",
        "Content-Type": "application/json"
    }

    try:
        response = requests.post(
            APIFY_RUN_URL,
            headers=headers,
            params={"clean": "true", "format": "json"},
            json=actor_input,
            timeout=300
        )

        if response.status_code == 401:
            raise RuntimeError("Apify API token invalid ya expired hai.")

        if response.status_code == 402:
            raise RuntimeError("Apify account mein sufficient credits nahi hain.")

        if response.status_code == 429:
            raise RuntimeError("Apify rate limit reached.")

        response.raise_for_status()

        data = response.json()

        if not isinstance(data, list):
            raise RuntimeError("Apify se unexpected response mila.")

        return data

    except requests.Timeout:
        raise RuntimeError("Apify request timeout ho gayi.")

    except requests.RequestException:
        raise RuntimeError("Apify service se connection failed.")


@router.post("/api/source")
def source_candidates(
    job_title: str = Form(...),
    location: str = Form(...),
    max_results: int = Form(5),
    keywords: str = Form("")
):
    if not job_title.strip() or not location.strip():
        raise HTTPException(
            status_code=400,
            detail="Job title aur location required hain."
        )

    keyword_list = [
        item.strip()
        for item in keywords.split(",")
        if item.strip()
    ]

    try:
        candidates = search_candidates(
            job_titles=[job_title.strip()],
            locations=[location.strip()],
            max_results=max_results,
            keywords=keyword_list or None
        )

        return {
            "status": "success",
            "purpose": "discovery_only",
            "count": len(candidates),
            "candidates": candidates
        }

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    except RuntimeError as e:
        raise HTTPException(status_code=502, detail=str(e))
