# Python Live Currency Converter CLI

A command-line currency converter in Python that fetches live exchange rates over HTTP, validates currency codes and amounts, and includes unit tests with mocked API responses.

## Problem
Hardcoded exchange rates quickly become stale, while naive scripts that call external APIs often crash on network timeouts, malformed JSON, invalid currency codes, or negative amounts. This project provides a modular converter with clean error handling and offline-friendly unit tests.

## Setup
- Python 3.x installed locally (or a browser-based Python runner such as Programiz).
- Internet access when running live lookups; no external packages or API keys required (uses Python's standard library `json`, `math`, `urllib`, and `unittest`).

## Methodology
- Separated ISO code normalization (`normalize_currency_code`), amount parsing (`parse_amount`), network rate retrieval (`fetch_rates`), and conversion math (`CurrencyConverter.convert`) from the CLI loop (`run_cli`).
- Defined a custom `CurrencyError` exception to handle bad user inputs, HTTP/network failures, and unexpected API payloads cleanly.
- Used `unittest.mock.patch` in `test_currency_converter.py` so rate-fetching and conversion logic can be tested deterministically without relying on live network availability.

## Key Findings
- Decoupling `CurrencyConverter` from `urllib.request.urlopen` lets unit tests verify conversion accuracy and edge cases reliably even without internet access.
- Validating currency codes and finite positive amounts upfront prevents bad requests from reaching the network layer.

## How to Run
1. Download or clone the repository.
2. Open a terminal or command prompt inside the project folder.
3. Run the currency converter CLI:
   ```bash
   python currency_converter.py
