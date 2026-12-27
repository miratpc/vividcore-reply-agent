# VividCore Reply Agent

**English** | [Türkçe](README.tr.md)

Fetches new tweets from selected X (Twitter) accounts, uses Claude to draft a reply suggestion for each one, and queues it in a dashboard for approval. You copy the reply and post it on X by hand; the system never sends anything automatically.

## How it works

```mermaid
flowchart LR
    X[X API] -->|new tweets| S[scraper.py]
    S --> A[agent.py]
    A -->|embedding| O[OpenAI]
    A <-->|similar examples| DB[(Supabase + pgvector)]
    A -->|tweet + examples + web search| C[Claude]
    C -->|suggestion: pending| DB
    DB <--> API[api.py]
    API <--> D[Dashboard]
    D -->|copy and post manually| X2[X]
```

| File | Purpose |
| --- | --- |
| `scraper.py` | Finds the latest unprocessed tweet of each account |
| `agent.py` | Retrieves similar examples and has Claude write the reply |
| `api.py` | FastAPI backend used by the dashboard |
| `dashboard/` | React + Vite interface |
| `schema.sql` | Supabase tables and search function |
| `seed_examples.py` | Loads 90 example replies into the database |

## Setup (Windows)

**1. Prerequisites.** Run in PowerShell, then close and reopen the window:

```powershell
winget install Python.Python.3.13
winget install OpenJS.NodeJS.LTS
winget install Git.Git
```

**2. Installation.** Double-click `kur.bat` ("install"). It installs the packages, creates the `.env` file and opens it in Notepad.

**3. Keys.** Fill in `.env`:

| Variable | Where to get it |
| --- | --- |
| `BRAND_HANDLE` | Handle of the X account the replies are written for (e.g. `@your_handle`) |
| `SUPABASE_URL`, `SUPABASE_KEY` | Supabase project settings (secret key) |
| `OPENAI_API_KEY` | platform.openai.com |
| `ANTHROPIC_API_KEY` | platform.claude.com |
| `TWITTER_*` | console.x.com |

**4. Database (only for a new Supabase project).** Run `schema.sql` in the SQL Editor, then:

```powershell
venv\Scripts\python seed_examples.py
```

## Usage

- `baslat.bat` ("start"): launches the API and the dashboard (http://localhost:3000)
- `tara.bat` ("scan"): fetches new tweets and generates reply suggestions

The scanned accounts are in the `TIER1` list in `scraper.py`; the tone of the replies is set by the prompt in `agent.py`. The dashboard interface and the prompt instructions are in Turkish; the generated replies are in English.

## Security

`.env` is not tracked by git; never put keys in code or commits. The API is only reachable from this computer (`127.0.0.1`) and has no authentication, so do not expose it to the internet.
