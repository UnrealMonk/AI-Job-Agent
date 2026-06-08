from typing import List
# pyrefly: ignore [missing-import]
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError
from src.models import JobListing, JobSearchQuery
from src.extractors.base import BaseExtractor

class WellfoundExtractor(BaseExtractor):
    def extract(self, query: JobSearchQuery) -> List[JobListing]:
        listings = []
        formatted_title = query.title.lower().replace(" ", "-")
        
        # If there's a location, Wellfound URL format includes it after the role
        if query.location:
            formatted_loc = query.location.lower().replace(" ", "-")
            url = f"https://wellfound.com/role/l/{formatted_title}/{formatted_loc}"
        else:
            url = f"https://wellfound.com/role/l/{formatted_title}"
            
        try:
            with sync_playwright() as p:
                # Running visibly to allow Cloudflare/DataDome JS challenge to pass
                browser = p.chromium.launch(headless=False)
                
                context = browser.new_context(
                    user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
                )
                page = context.new_page()
                
                print(f"Navigating to Wellfound (Playwright visible mode): {url}")
                page.goto(url, wait_until="domcontentloaded", timeout=60000)
                
                # We wait an extended time just in case a manual Captcha click is required
                try:
                    # Look for job result containers or company links
                    page.wait_for_selector('div[class*="styles_result__"], div[class*="styles_jobListings__"], a[href*="/company/"]', timeout=25000)
                except PlaywrightTimeoutError:
                    print(f"Timeout waiting for job cards on Wellfound. You might need to manually click the Captcha if it popped up!")
                    # We don't return immediately, we give it one last try to scrape whatever is on the screen
                
                # Small delay to ensure React components render
                page.wait_for_timeout(3000)
                
                jobs_data = page.evaluate('''() => {
                    const jobs = [];
                    // Look for common Wellfound job card containers
                    const cards = document.querySelectorAll('div[class*="styles_component__"]');
                    
                    if (cards.length === 0) {
                        // Fallback: look for job links
                        const links = document.querySelectorAll('a[href*="/jobs/"]');
                        links.forEach(a => {
                            if (a.innerText && a.innerText.length > 5) {
                                jobs.push({
                                    title: a.innerText.trim(),
                                    company: "Unknown",
                                    location: "Unknown",
                                    url: a.href,
                                    description: ""
                                });
                            }
                        });
                        return jobs;
                    }
                    
                    cards.forEach(card => {
                        // Try to find title and company within the card
                        const titleEl = card.querySelector('span[class*="styles_title__"], h2, a[class*="styles_title__"]');
                        const companyEl = card.querySelector('h2[class*="styles_name__"], h4');
                        const aTag = card.querySelector('a[href*="/jobs/"], a[href*="/company/"]');
                        
                        if (titleEl || aTag) {
                            let jobTitle = titleEl ? titleEl.innerText.trim() : (aTag ? aTag.innerText.trim() : 'Unknown');
                            
                            // Don't add generic navigation links
                            if (jobTitle.length > 3 && !jobTitle.toLowerCase().includes("show more")) {
                                jobs.push({
                                    title: jobTitle,
                                    company: companyEl ? companyEl.innerText.trim() : 'Unknown',
                                    location: 'Remote/Hybrid',
                                    url: aTag ? aTag.href : '',
                                    description: ''
                                });
                            }
                        }
                    });
                    
                    return jobs;
                }''')
                
                for job in jobs_data:
                    job_url = job.get('url', '')
                    if job_url and not job_url.startswith('http'):
                        job_url = f"https://wellfound.com{job_url}"
                        
                    # Basic deduplication inside the loop to avoid adding the same generic links
                    if len(job.get('title', '')) > 2:
                        listings.append(JobListing(
                            title=job.get('title', ''),
                            company=job.get('company', ''),
                            location=query.location if query.location else 'Remote/Hybrid',
                            url=job_url if job_url else url,
                            platform='Wellfound',
                            description_snippet=job.get('description', '')[:200]
                        ))
                        
                browser.close()
        except Exception as e:
            print(f"Error fetching from Wellfound: {e}")
            
        return listings
