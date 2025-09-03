# llm_eval.py
import os, json, time
from airtable_client import get_table
from config import APPLICANTS_TABLE, OPENAI_API_KEY

# This example uses OpenAI's python library. Make sure OPENAI_API_KEY is set.
try:
    import openai
except Exception:
    openai = None

PROMPT_TEMPLATE = """You are a recruiting analyst. Given this JSON applicant profile, do four things:
1. Provide a concise 75-word summary.
2. Rate overall candidate quality from 1-10 (higher is better).
3. List any data gaps or inconsistencies you notice.
4. Suggest up to three follow-up questions to clarify gaps.

Return exactly:
Summary: <text>
Score: <integer>
Issues: <comma-separated list or 'None'>
Follow-Ups: <bullet list>

JSON:
{json_data}
"""

def evaluate_applicant(applicant_record_id, max_retries=3):
    if openai is None:
        raise RuntimeError("openai library not installed. pip install openai")

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY not set in environment.")

    openai.api_key = api_key
    applicants = get_table(APPLICANTS_TABLE)
    record = applicants.get(applicant_record_id)
    compressed_json = record["fields"].get("Compressed JSON")
    if not compressed_json:
        raise ValueError("No Compressed JSON to evaluate.")

    prompt = PROMPT_TEMPLATE.format(json_data=compressed_json)

    backoff = 1
    for attempt in range(max_retries):
        try:
            resp = openai.ChatCompletion.create(
                model="gpt-4o-mini",
                messages=[{"role":"user","content":prompt}],
                max_tokens=350,
                temperature=0.0
            )
            text = resp["choices"][0]["message"]["content"]

            # Simple parsing (expects exact format)
            summary = text.split("Summary:")[1].split("Score:")[0].strip()
            score = text.split("Score:")[1].split("Issues:")[0].strip()
            issues = text.split("Issues:")[1].split("Follow-Ups:")[0].strip()
            followups = text.split("Follow-Ups:")[1].strip()

            applicants.update(applicant_record_id, {
                "LLM Summary": summary,
                "LLM Score": score,
                "LLM Follow-Ups": followups
            })
            return {"summary": summary, "score": score, "issues": issues, "followups": followups}
        except Exception as e:
            time.sleep(backoff)
            backoff *= 2
    raise RuntimeError("LLM evaluation failed after retries.")
