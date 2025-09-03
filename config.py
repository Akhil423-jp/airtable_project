# config.py
import os

AIRTABLE_BASE_ID = os.getenv("AIRTABLE_BASE_ID")
AIRTABLE_API_KEY = os.getenv("AIRTABLE_API_KEY")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

APPLICANTS_TABLE = "Applicants"
PERSONAL_TABLE = "Personal Details"
EXPERIENCE_TABLE = "Work Experience"
SALARY_TABLE = "Salary Preferences"
SHORTLIST_TABLE = "Shortlisted Leads"

TIER1_COMPANIES = {"Google", "Meta", "OpenAI", "Microsoft", "Amazon"}
ALLOWED_COUNTRIES = {"US", "Canada", "UK", "Germany", "India"}
