# decompress_applicant.py
import json
from airtable_client import get_table
from config import APPLICANTS_TABLE, PERSONAL_TABLE, EXPERIENCE_TABLE, SALARY_TABLE

def decompress_applicant(applicant_record_id):
    applicants = get_table(APPLICANTS_TABLE)
    personal = get_table(PERSONAL_TABLE)
    exp = get_table(EXPERIENCE_TABLE)
    salary = get_table(SALARY_TABLE)

    record = applicants.get(applicant_record_id)
    compressed_json = record["fields"].get("Compressed JSON")
    if not compressed_json:
        raise ValueError("No Compressed JSON found on Applicants record.")

    compressed = json.loads(compressed_json)

    # Upsert personal (assumes one-to-one)
    if compressed.get("personal"):
        # Try to find existing personal by Applicant ID
        existing = personal.all(formula=f"{{Applicant ID}}="{applicant_record_id}"")
        fields = compressed["personal"].copy()
        fields["Applicant ID"] = [applicant_record_id]
        if existing:
            # update first match
            personal.update(existing[0]["id"], fields)
        else:
            personal.create(fields)

    # Recreate experience: remove existing then insert to match JSON state
    existing_exp = exp.all(formula=f"{{Applicant ID}}="{applicant_record_id}"")
    for e in existing_exp:
        try:
            exp.delete(e["id"])
        except Exception:
            pass
    for job in compressed.get("experience", []):
        job_fields = job.copy()
        job_fields["Applicant ID"] = [applicant_record_id]
        exp.create(job_fields)

    # Upsert salary
    if compressed.get("salary"):
        existing_salary = salary.all(formula=f"{{Applicant ID}}="{applicant_record_id}"")
        sfields = compressed["salary"].copy()
        sfields["Applicant ID"] = [applicant_record_id]
        if existing_salary:
            salary.update(existing_salary[0]["id"], sfields)
        else:
            salary.create(sfields)

if __name__ == "__main__":
    import sys
    if len(sys.argv) != 2:
        print("Usage: python decompress_applicant.py <ApplicantRecordId>")
    else:
        decompress_applicant(sys.argv[1])
        print("Decompression complete.")
