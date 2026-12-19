import pytest

from config import normalize_url


@pytest.mark.parametrize("raw", [
    "Macbook-Pro-M5.local:1234",
    "http://Macbook-Pro-M5.local:1234",
    "http://Macbook-Pro-M5.local:1234/",
    "http://Macbook-Pro-M5.local:1234/v1",
    " Macbook-Pro-M5.local:1234/v1/ ",
])
def test_normalize_url(raw):
    assert normalize_url(raw) == "http://Macbook-Pro-M5.local:1234"
