# Rental Listings Agent (Santo Domingo)

## What it is

A small Anthropic tool-use agent that collects rental listings and writes validated rows to a CSV compatible with the rental price estimator. This is the standalone portfolio demo; active platform development continues in Tasador SD.

## Problem

Rental data gathered from classifieds can be incomplete, inconsistent, or outside the model's supported sectors. This project applies explicit field checks and provenance tracking before a row enters the estimator's data contract.

## Features

- Tool-use loop with page-fetch, listing-save, and run-finish tools.
- Robots.txt checks, a three-second fetch interval, request timeout, and page-size cap.
- Hard fetch and turn budgets; duplicate source URLs are skipped.
- Schema/range validation, normalized sectors, capture-date stamping, and CSV output.
- `--dry-run` executes the pipeline with a scripted client and bundled fixture, without API calls or network access.

## How it works

The agent starts from a configured seed URL, reads page text and links, and chooses tool calls. `FetchSession` gates and cleans requests; `ListingStore` validates, deduplicates, and appends rows. The model cannot supply the capture date. The CSV includes estimator features plus `source_url` and `collected_at` audit columns.

## Stack

Python 3.10+, Anthropic SDK, Requests, BeautifulSoup, python-dotenv, and truststore.

## Structure

- `agent.py`: CLI, tool definitions, agent loop, and offline scripted client.
- `tools.py`: responsible fetch behavior and CSV storage.
- `schema.py`: supported sectors and field validation.
- `data/samples/sample_listing.html`: explicitly synthetic offline fixture.
- `tests/`: standard-library automated tests.

## Setup

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Set `ANTHROPIC_API_KEY` in `.env` before a live run. Keep that file private; it is ignored by Git.

## Usage

Run an offline demonstration:

```powershell
python agent.py --dry-run
```

Collect listings live (this makes paid API calls and requests public pages):

```powershell
python agent.py --target 20 --max-fetches 25 --max-turns 60
```

Use `--out path.csv` to choose an output path. The CLI rejects target, fetch, or turn limits below 1.

## Tests

```powershell
python -m unittest discover -s tests -v
```

Tests cover valid and invalid schema data, sector normalization, CSV save/date stamping, duplicate rejection, and offline fixture cleanup.

## Synthetic data and simulations

The bundled HTML fixture and the scripted dry-run tool calls are synthetic. They imitate the shape of a listing only to exercise the pipeline. They are not market observations and must not be used to claim rental prices or model performance. Live collection writes real public listing data and must obey each site's terms and robots.txt.

## Limitations

- Only SuperCasas is configured as a live source; client-rendered Corotos pages are not supported.
- Site markup can change, and the agent may fail to identify fields even when present.
- `robots.txt` network errors currently fail open, while request errors are returned to the agent.
- No live collection run or paid API request is part of the automated tests.
- Estimated API cost uses fixed default-model rates and may not match current pricing or a selected model.

## Next steps

- Add a controlled recorded-page test corpus for extractor behavior.
- Reconcile model pricing from an authoritative source before quoting live run costs.
- Add another source only after confirming its access rules and making its content extractable without bypassing protections.
