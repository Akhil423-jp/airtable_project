# airtable_client.py
from pyairtable import Table
from config import AIRTABLE_API_KEY, AIRTABLE_BASE_ID

def get_table(table_name):
    """
    Returns a pyairtable.Table instance for the given table name.
    Requires AIRTABLE_API_KEY and AIRTABLE_BASE_ID environment variables.
    """
    return Table(AIRTABLE_API_KEY, AIRTABLE_BASE_ID, table_name)
