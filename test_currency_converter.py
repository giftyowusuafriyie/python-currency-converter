import io
import json
import unittest
from unittest.mock import patch

from currency_converter import (
    CurrencyConverter,
    CurrencyError,
    fetch_rates,
    normalize_currency_code,
    parse_amount,
)


class _FakeResponse:
    def __init__(self, payload: dict) -> None:
        self._raw = json.dumps(payload).encode("utf-8")

    def read(self) -> bytes:
        return self._raw

    def __enter__(self) -> "_FakeResponse":
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        return None


class TestCurrencyValidation(unittest.TestCase):
    def test_normalize_currency_code(self):
        self.assertEqual(normalize_currency_code("  usd "), "USD")
        self.assertEqual(normalize_currency_code("ghs"), "GHS")

    def test_invalid_currency_codes_rejected(self):
        for bad in ("", "US", "USDD", "12A", "U$D"):
            with self.subTest(code=bad):
                with self.assertRaises(CurrencyError):
                    normalize_currency_code(bad)

    def test_parse_amount_valid_and_invalid(self):
        self.assertEqual(parse_amount(" 125.75 "), 125.75)
        for bad in ("", "abc", "0", "-40", "nan", "inf"):
            with self.subTest(amount=bad):
                with self.assertRaises(CurrencyError):
                    parse_amount(bad)


class TestCurrencyConverter(unittest.TestCase):
    def test_convert_with_sample_rates(self):
        converter = CurrencyConverter("USD", {"EUR": 0.92, "GHS": 15.8})
        self.assertEqual(converter.convert(100, "eur"), 92.0)
        self.assertEqual(converter.convert(10, "GHS"), 158.0)

    def test_unsupported_target_currency_raises(self):
        converter = CurrencyConverter("USD", {"EUR": 0.92})
        with self.assertRaises(CurrencyError):
            converter.convert(50, "JPY")

    def test_fetch_rates_with_mocked_response(self):
        sample_payload = {
            "result": "success",
            "rates": {"USD": 1.0, "EUR": 0.915, "GBP": 0.785},
        }
        with patch("urllib.request.urlopen", return_value=_FakeResponse(sample_payload)):
            rates = fetch_rates("usd")
            self.assertEqual(rates["EUR"], 0.915)
            self.assertEqual(rates["GBP"], 0.785)


if __name__ == "__main__":
    unittest.main()
