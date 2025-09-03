# Mercor Airtable Mini-Project

Files:
- config.py : environment + constants
- airtable_client.py : small wrapper around pyairtable.Table
- compress_applicant.py : build compressed JSON from child tables and store on Applicants
- decompress_applicant.py : read compressed JSON and upsert child tables to match
- shortlist.py : evaluate rules and create Shortlisted Leads record
- llm_eval.py : call an LLM to produce summary, score, follow-ups
- schema.json : Airtable schema description

Setup:
1. Create an Airtable base with the tables and fields listed in schema.json.
2. Install dependencies:
   pip install pyairtable openai
3. Set environment variables:
   export AIRTABLE_API_KEY=your_key
   export AIRTABLE_BASE_ID=your_base_id
   export OPENAI_API_KEY=your_openai_key

Usage examples:
- Compress an applicant:
  python compress_applicant.py <ApplicantRecordId>

- Decompress an applicant:
  python decompress_applicant.py <ApplicantRecordId>

- Shortlist:
  python shortlist.py <ApplicantRecordId>

- LLM evaluation:
  python llm_eval.py <ApplicantRecordId>
