"""Live currency converter using real-time exchange rates plus an interactive CLI."""

import json
import math
import urllib.error
import urllib.request


class CurrencyError(Exception):
    """Raised for invalid currency inputs, amounts, or rate lookup failures."""


DEFAULT_API_URL = "https://open.er-api.com/v6/latest/{base}"


def fetch_rates(base_currency: str, api_url: str = DEFAULT_API_URL, timeout: float = 10.0) -> dict[str, float]:
    """Fetch exchange rates for a base currency code."""
    code = normalize_currency_code(base_currency)
    url = api_url.format(base=code)

    try:
        with urllib.request.urlopen(url, timeout=timeout) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        raise CurrencyError(f"Network error while fetching rates for {code}.") from exc
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise CurrencyError("Received invalid response data from exchange-rate service.") from exc

    if payload.get("result") != "success" or not isinstance(payload.get("rates"), dict):
        raise CurrencyError(f"Exchange-rate service could not provide rates for {code}.")

    rates: dict[str, float] = {}
    for target, rate in payload["rates"].items():
        if isinstance(target, str) and isinstance(rate, (int, float)) and math.isfinite(rate) and rate > 0:
            rates[target.upper()] = float(rate)

    if not rates:
        raise CurrencyError(f"No valid rates returned for {code}.")
    return rates


def normalize_currency_code(code: str) -> str:
    """Validate and normalize a 3-letter ISO currency code."""
    cleaned = code.strip().upper()
    if len(cleaned) != 3 or not cleaned.isalpha():
        raise CurrencyError(f"Invalid currency code '{code}'. Use a 3-letter code like USD, EUR, or GHS.")
    return cleaned


def parse_amount(text: str) -> float:
    """Parse a positive finite amount from user text."""
    try:
        value = float(text.strip())
    except (ValueError, AttributeError):
        raise CurrencyError(f"'{text}' is not a valid amount.") from None
    if not math.isfinite(value) or value <= 0:
        raise CurrencyError("Amount must be greater than zero.")
    return value


class CurrencyConverter:
    """Converts amounts using a supplied or fetched exchange-rate table."""

    def __init__(self, base_currency: str, rates: dict[str, float]) -> None:
        self.base_currency = normalize_currency_code(base_currency)
        if not rates:
            raise CurrencyError("Exchange rates dictionary cannot be empty.")
        self.rates: dict[str, float] = {self.base_currency: 1.0}
        for code, rate in rates.items():
            norm_code = normalize_currency_code(code)
            if not math.isfinite(rate) or rate <= 0:
                raise CurrencyError(f"Invalid rate for {norm_code}.")
            self.rates[norm_code] = float(rate)

    @classmethod
    def from_live_rates(cls, base_currency: str, api_url: str = DEFAULT_API_URL) -> "CurrencyConverter":
        code = normalize_currency_code(base_currency)
        rates = fetch_rates(code, api_url=api_url)
        return cls(code, rates)

    def convert(self, amount: float, to_currency: str) -> float:
        if not math.isfinite(amount) or amount <= 0:
            raise CurrencyError("Amount must be a positive finite number.")
        target = normalize_currency_code(to_currency)
        if target not in self.rates:
            raise CurrencyError(f"Target currency '{target}' is not supported.")
        return round(float(amount) * self.rates[target], 2)


def run_cli() -> None:
    """Run an interactive currency converter session."""
    print("Live Currency Converter CLI")
    print("Type 'quit' at any prompt to exit.\n")

    while True:
        base_input = input("Base currency (e.g., USD, EUR, GHS): ").strip()
        if base_input.lower() in ("quit", "q"):
            print("Goodbye!")
            break

        target_input = input("Target currency (e.g., EUR, USD, GHS): ").strip()
        if target_input.lower() in ("quit", "q"):
            print("Goodbye!")
            break

        amount_input = input("Amount to convert: ").strip()
        if amount_input.lower() in ("quit", "q"):
            print("Goodbye!")
            break

        try:
            amount = parse_amount(amount_input)
            converter = CurrencyConverter.from_live_rates(base_input)
            target = normalize_currency_code(target_input)
            converted = converter.convert(amount, target)
            print(f"{amount:.2f} {converter.base_currency} = {converted:.2f} {target}\n")
        except CurrencyError as err:
            print(f"Error: {err}\n")

        again = input("Convert another? (y/n): ").strip().lower()
        if again not in ("y", "yes"):
            print("Goodbye!")
            break


if __name__ == "__main__":
    run_cli()
