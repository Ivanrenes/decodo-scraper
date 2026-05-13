---
name: scraper
description: Scrape web pages as HTML using the Decodo Scraper OpenClaw Skill.
homepage: https://decodo.com
credentials:
  - DECODO_AUTH_TOKEN
env:
  required:
    - DECODO_AUTH_TOKEN
---

# Decodo Scraper OpenClaw Skill

Use this skill to fetch the content of a web page via the [Decodo Web Scraping API](https://help.decodo.com/docs/web-scraping-api-google-search). The API returns the page as **HTML**. The script writes that body to the **`results/`** directory (repo root) and prints a **JSON summary on stdout** (`url`, `path`, `absolute_path`, `bytes`).

**Authentication:** Set `DECODO_AUTH_TOKEN` (Basic auth token from Decodo Dashboard → Scraping APIs) in your environment or in a `.env` file in the repo root.

**Errors:** On failure the script writes a JSON error to stderr and exits with code 1.

---

## Scrape URL

**Command:**
```bash
python3 tools/scrape.py --url "https://example.com"
```

**Examples:**
```bash
python3 tools/scrape.py --url "https://example.com"
python3 tools/scrape.py --url "https://news.ycombinator.com/"
```

**Output:** On success, **stdout** is a single JSON object, for example:
`{"url":"https://example.com/","path":"results/example.com_a1b2c3d4e5f6.html","absolute_path":"/…/decodo-scraper/results/example.com_a1b2c3d4e5f6.html","bytes":12345}`

The scraped HTML is saved under **`results/`**; filename is derived from the host plus a short hash of the URL (same URL overwrites the same file). If the API returns non-string content, it is saved as JSON (`.json`) instead.
