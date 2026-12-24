import pytest
from modules.utils import parse_iso_date

def test_valid_iso_date():
    assert parse_iso_date("2027-01-08").isoformat() == "2027-01-08"

def test_invalid_iso_date():
    with pytest.raises(ValueError):
        parse_iso_date("08/01/2027")
