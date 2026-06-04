import requests
from datetime import datetime, timedelta
from config import KEYWORDS

seen_jobs = set()

# =========================
# AMS AUSTRIA
# =========================

def get_ams_jobs():
    url = "https://jobs.ams.at/public/emps/jobs?query=Elektrotechniker"

    try:
        r = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=15)
        r.raise_for_status()

        data = r.json() if r.headers.get("content-type", "").startswith("application/json") else []

        jobs = []

        for job in data if isinstance(data, list) else []:

            title = job.get("titel", "")
            job_id = job.get("id", "") or job.get("uuid", "")

            if not job_id:
                continue

            link = f"https://jobs.ams.at/public/emps/jobs/{job_id}"

            jobs.append({
                "title": title,
                "company": job.get("arbeitgeber", "AMS"),
                "location": job.get("arbeitsort", {}).get("ort", ""),
                "link": link
            })

        return jobs

    except Exception as e:
        print("AMS error:", e)
        return []


# =========================
# GERMANY API
# =========================

def get_germany_jobs():
    url = "https://rest.arbeitsagentur.de/jobboerse/jobsuche-service/pc/v4/jobs"

    headers = {
        "X-API-Key": "jobboerse-jobsuche",
        "User-Agent": "Mozilla/5.0"
    }

    params = {
        "was": "Elektrotechniker",
        "wo": "Deutschland",
        "size": 50
    }

    try:
        r = requests.get(url, headers=headers, params=params, timeout=15)
        r.raise_for_status()

        data = r.json()
        jobs = data.get("stellenangebote", [])

        results = []

        for job in jobs:

            ref = job.get("refnr", "")
            if not ref:
                continue

            link = f"https://www.arbeitsagentur.de/jobsuche/jobdetail/{ref}"

            results.append({
                "title": job.get("titel", ""),
                "company": job.get("arbeitgeber", ""),
                "location": job.get("arbeitsort", {}).get("ort", ""),
                "link": link
            })

        return results

    except Exception as e:
        print("DE error:", e)
        return []


# =========================
# FILTER + DEDUP
# =========================

def filter_jobs(jobs):
    global seen_jobs

    filtered = []

    for job in jobs:

        text = (job["title"] + job.get("company", "")).lower()

        if not any(k.lower() in text for k in KEYWORDS):
            continue

        if job["link"] in seen_jobs:
            continue

        seen_jobs.add(job["link"])
        filtered.append(job)

    return filtered