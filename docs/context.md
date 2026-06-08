# AI Job Agent - Project Context

## Problem Statement
Job hunting involves repeatedly visiting multiple platforms to search for roles that match specific criteria. This process is time-consuming, repetitive, and inefficient. To streamline this, we need an automated solution that aggregates job listings from various platforms into a single, unified format for easier tracking and application.

## Goal
To build an automated AI Job Agent that takes a job role and location as input (e.g., Role: "Product Manager", Location: "Bangalore") and scrapes or fetches relevant targeted job listings from the following platforms:
1. **Naukri** (using HTML scraping via Playwright)
2. **RemoteOK** (using Public API)
3. **Wellfound** (formerly AngelList Talent, using HTML scraping via Playwright to bypass Cloudflare)

The agent will aggregate the results and store them in a standardized `jobs.csv` file, allowing the user to easily filter, sort, and track job opportunities in one place.

## Phase 5 Details
In Phase 5, the CLI is fully integrated into `src/main.py`. The agent takes the job role and location directly from the user, and then triggers all three boards (Naukri, RemoteOK, Wellfound) concurrently. Users can optionally specify the `--sources` flag to selectively trigger specific boards. Output is saved to a timestamped CSV in the `output/` directory.
