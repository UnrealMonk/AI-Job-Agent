import argparse
import os
import pandas as pd
from datetime import datetime
# pyrefly: ignore [missing-import]
from dotenv import load_dotenv
from concurrent.futures import ThreadPoolExecutor

from src.models import JobSearchQuery
from src.extractors.remoteok import RemoteOKExtractor
from src.extractors.wellfound import WellfoundExtractor
from src.extractors.naukri import NaukriExtractor

def main():
    # Load environment variables
    load_dotenv()
    
    parser = argparse.ArgumentParser(description="AI Job Agent - Scrape jobs from multiple platforms")
    parser.add_argument("--role", type=str, required=True, help="Job role (e.g., 'Product Manager')")
    parser.add_argument("--location", type=str, default="", help="Job location (e.g., 'Bangalore')")
    parser.add_argument("--sources", type=str, default="naukri,remoteok,wellfound", help="Comma-separated list of sources to scrape (e.g. 'naukri,remoteok'). Default: all")
    
    args = parser.parse_args()
    
    search_query = JobSearchQuery(title=args.role, location=args.location)
    
    # Process --sources
    sources_to_run = [s.strip().lower() for s in args.sources.split(',')]
    
    print(f"Starting AI Job Agent...")
    print(f"Role: '{search_query.title}'")
    print(f"Location: '{search_query.location if search_query.location else 'Any/Global'}'")
    print(f"Sources: {', '.join(sources_to_run).upper()}\n")
    
    # Instantiate based on sources flag
    extractors = []
    if "naukri" in sources_to_run:
        extractors.append(NaukriExtractor())
    if "remoteok" in sources_to_run:
        extractors.append(RemoteOKExtractor())
    if "wellfound" in sources_to_run:
        extractors.append(WellfoundExtractor())
        
    if not extractors:
        print("No valid sources provided. Please check the --sources flag.")
        return
    
    all_jobs = []
    source_counts = {}
    
    # Run extractors concurrently using ThreadPoolExecutor
    with ThreadPoolExecutor(max_workers=len(extractors)) as executor:
        # Map extractors to their execution
        future_to_extractor = {executor.submit(ext.extract, search_query): ext for ext in extractors}
        for future in future_to_extractor:
            ext = future_to_extractor[future]
            platform_name = ext.__class__.__name__.replace("Extractor", "")
            try:
                jobs = future.result()
                print(f"[{platform_name}] Extracted {len(jobs)} jobs.")
                all_jobs.extend(jobs)
                source_counts[platform_name] = len(jobs)
            except Exception as exc:
                print(f"[{platform_name}] generated an exception: {exc}")
                source_counts[platform_name] = 0

    if not all_jobs:
        print("\nNo jobs found across any platforms.")
        return

    # Convert to DataFrame
    df = pd.DataFrame([job.model_dump() for job in all_jobs])
    
    # Basic Deduplication: Drop jobs with exact same URL
    initial_count = len(df)
    df.drop_duplicates(subset=["url"], inplace=True)
    final_count = len(df)
    
    # Ensure output directory exists
    os.makedirs("output", exist_ok=True)
    
    # Generate timestamped filename
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_path = os.path.join("output", f"jobs_{timestamp}.csv")
    
    # Save to CSV
    df.to_csv(output_path, index=False)
    
    # Print summary
    print("\n" + "="*40)
    print("        AI JOB AGENT SUMMARY")
    print("="*40)
    print(f"Total Jobs Extracted: {initial_count}")
    print(f"Unique Jobs Saved:    {final_count}")
    print("-" * 40)
    for source, count in source_counts.items():
        print(f"{source}: {count} jobs")
    print("-" * 40)
    print(f"Output File Saved To: {output_path}")
    print("="*40 + "\n")

if __name__ == "__main__":
    main()
