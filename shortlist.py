# shortlist.py
import json
from airtable_client import get_table
from config import APPLICANTS_TABLE, SHORTLIST_TABLE, TIER1_COMPANIES, ALLOWED_COUNTRIES

def evaluate_and_shortlist(applicant_record_id):
    applicants = get_table(APPLICANTS_TABLE)
    shortlist = get_table(SHORTLIST_TABLE)

    record = applicants.get(applicant_record_id)
    compressed_json = record["fields"].get("Compressed JSON")
    if not compressed_json:
        raise ValueError("Compressed JSON missing; run compression first.")

    data = json.loads(compressed_json)

    # Simple experience calc (if Start/End present, more logic could be added)
    experience_years = 0
    tier1_hit = False
    for job in data.get("experience", []):
        company = job.get("Company") or job.get("company") or job.get("company_name")
        if company and any(t.lower() == company.lower() for t in TIER1_COMPANIES):
            tier1_hit = True
        # naive: each experience entry counts as 1 year fallback
        experience_years += 1

    salary = data.get("salary", {})
    try:
        rate = float(salary.get("Preferred Rate", 999))
    except Exception:
        rate = 999
    try:
        availability = float(salary.get("Availability", 0))
    except Exception:
        availability = 0

    location = (data.get("personal", {}).get("Location") or "").lower()
    location_ok = any(c.lower() in location for c in ALLOWED_COUNTRIES)

    passed = ((experience_years >= 4) or tier1_hit) and (rate <= 100) and (availability >= 20) and location_ok

    if passed:
        reason = f"ExperienceYears={experience_years}, Tier1={tier1_hit}, Rate={rate}, Availability={availability}, LocationOK={location_ok}"
        shortlist.create({
            "Applicant": [applicant_record_id],
            "Compressed JSON": compressed_json,
            "Score Reason": reason
        })
        return True, reason
    return False, "Did not meet criteria."

if __name__ == "__main__":
    import sys
    if len(sys.argv) != 2:
        print("Usage: python shortlist.py <ApplicantRecordId>")
    else:
        ok, reason = evaluate_and_shortlist(sys.argv[1])
        print("Shortlisted:", ok, "| Reason:", reason)
