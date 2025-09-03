# compress_applicant.py
import json
from airtable_client import get_table
from config import APPLICANTS_TABLE, PERSONAL_TABLE, EXPERIENCE_TABLE, SALARY_TABLE

def compress_applicant(applicant_record_id):
    applicants = get_table(APPLICANTS_TABLE)
    personal = get_table(PERSONAL_TABLE)
    exp = get_table(EXPERIENCE_TABLE)
    salary = get_table(SALARY_TABLE)

    # Fetch child rows linked to Applicant ID (stored as linked record id)
    personal_rows = personal.all(formula=f"{{Applicant ID}}="{applicant_record_id}"")
    exp_rows = exp.all(formula=f"{{Applicant ID}}="{applicant_record_id}"")
    salary_rows = salary.all(formula=f"{{Applicant ID}}="{applicant_record_id}"")

    compressed = {
        "personal": personal_rows[0]["fields"] if personal_rows else {},
        "experience": [r["fields"] for r in exp_rows],
        "salary": salary_rows[0]["fields"] if salary_rows else {}
    }

    # Write compressed JSON back to Applicants record (field: Compressed JSON)
    applicants.update(applicant_record_id, {"Compressed JSON": json.dumps(compressed)})
    return compressed

if __name__ == "__main__":
    import sys
    if len(sys.argv) != 2:
        print("Usage: python compress_applicant.py <ApplicantRecordId>")
    else:
        rid = sys.argv[1]
        out = compress_applicant(rid)
        print("Compressed JSON written for:", rid)
        print(out)
