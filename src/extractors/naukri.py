from typing import List
# pyrefly: ignore [missing-import]
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError
from src.models import JobListing, JobSearchQuery
from src.extractors.base import BaseExtractor

class NaukriExtractor(BaseExtractor):
    def extract(self, query: JobSearchQuery) -> List[JobListing]:
        listings = []
        formatted_title = query.title.lower().replace(" ", "-")
        formatted_loc = query.location.lower().replace(" ", "-") if query.location else ""
        
        max_pages = 3
        
        try:
            with sync_playwright() as p:
                # We are intentionally setting headless=False to bypass bot detection.
                browser = p.chromium.launch(headless=False)
                
                # Setting a realistic user agent
                context = browser.new_context(
                    user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
                )
                page = context.new_page()
                
                for current_page in range(1, max_pages + 1):
                    # Construct URL dynamically based on page number
                    if formatted_loc:
                        if current_page == 1:
                            url = f"https://www.naukri.com/{formatted_title}-jobs-in-{formatted_loc}"
                        else:
                            url = f"https://www.naukri.com/{formatted_title}-jobs-in-{formatted_loc}-{current_page}"
                    else:
                        if current_page == 1:
                            url = f"https://www.naukri.com/{formatted_title}-jobs"
                        else:
                            url = f"https://www.naukri.com/{formatted_title}-jobs-{current_page}"
                            
                    print(f"Navigating to Naukri (Page {current_page}): {url}")
                    page.goto(url, wait_until="domcontentloaded", timeout=45000)
                    
                    # Wait for job cards to appear
                    try:
                        page.wait_for_selector('.srp-jobtuple-wrapper, .jobTuple', timeout=20000)
                    except PlaywrightTimeoutError:
                        print(f"Timeout or no more jobs on Naukri for URL: {url}")
                        break # Stop pagination if we hit the end of results or get blocked
                    
                    # Execute JavaScript in the browser to extract the list of jobs
                    jobs_data = page.evaluate('''() => {
                        const jobs = [];
                        const cards = document.querySelectorAll('.srp-jobtuple-wrapper, .jobTuple');
                        
                        cards.forEach(card => {
                            const titleEl = card.querySelector('.title, .job-title, a.title');
                            const companyEl = card.querySelector('.comp-name, .companyInfo a, a.comp-name');
                            const locEl = card.querySelector('.locWdth, .location, span.locWdth');
                            const descEl = card.querySelector('.job-desc, .ellipsis');
                            
                            if (titleEl && titleEl.innerText) {
                                jobs.push({
                                    title: titleEl.innerText.trim(),
                                    url: titleEl.href || '',
                                    company: companyEl ? companyEl.innerText.trim() : 'Unknown',
                                    location: locEl ? locEl.innerText.trim() : 'Unknown',
                                    description: descEl ? descEl.innerText.trim() : ''
                                });
                            }
                        });
                        return jobs;
                    }''')
                    
                    if not jobs_data:
                        print(f"No more jobs found on page {current_page}. Ending Naukri scrape.")
                        break
                        
                    for job in jobs_data:
                        job_url = job.get('url', '')
                        if job_url and not job_url.startswith('http'):
                            job_url = ""
                            
                        listings.append(JobListing(
                            title=job.get('title', ''),
                            company=job.get('company', ''),
                            location=job.get('location', ''),
                            url=job_url,
                            platform='Naukri',
                            description_snippet=job.get('description', '')[:200]
                        ))
                    
                    # Small delay between page navigations to mimic human behavior
                    page.wait_for_timeout(2000)
                    
                browser.close()
        except Exception as e:
            print(f"Error fetching from Naukri: {e}")
            
        return listings
