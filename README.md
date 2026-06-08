# AI Job Agent

A powerful, automated job agent that takes a specific job role and location as input, and aggregates job listings from Naukri, RemoteOK, and Wellfound into a standardized CSV file.

## Features
- **Direct Input**: Takes exact job role and location parameters.
- **Multi-Platform Support**: Scrapes Naukri, RemoteOK, and Wellfound concurrently.
- **Bypass Bot Protection**: Uses visible Playwright browsers to bypass aggressive CAPTCHAs like Cloudflare and DataDome.
- **Timestamped Output**: Saves standardized results to an `output/` directory automatically.

## Setup
1. Ensure you have Python installed.
2. Create a virtual environment and activate it.
3. Install dependencies:
   ```bash
   pip install playwright pydantic httpx pandas python-dotenv
   ```
4. Install Playwright browsers:
   ```bash
   playwright install chromium
   ```

## Usage
Run the agent as a Python module, passing your specific job role and location:

```bash
python -m src.main --role "Product Manager" --location "Bangalore"
```

### Filtering Sources
You can use the `--sources` flag to specify exactly which job boards you want to scrape (comma-separated). This is useful if you want to skip platforms that require manual CAPTCHA solving, or if you only want specific sources.

```bash
python -m src.main --role "Software Engineer" --location "London" --sources naukri,remoteok
```

### Outputs
The agent will print a summary of the extracted jobs to your terminal and save the combined, deduplicated results as a CSV in the `output/` directory (e.g., `output/jobs_20240501_123000.csv`).
