from datetime import date

def parse_iso_date(value: str):
    return date.fromisoformat(value)
