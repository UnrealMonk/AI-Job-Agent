# pyrefly: ignore [missing-import]
import httpx
from typing import List
from src.models import JobListing, JobSearchQuery
from src.extractors.base import BaseExtractor

class RemoteOKExtractor(BaseExtractor):
    def extract(self, query: JobSearchQuery) -> List[JobListing]:
        listings = []
        # Format tags for API (RemoteOK uses comma separated or plus separated tags)
        tags = []
        if query.title:
            tags.append(query.title.lower().replace(" ", "+"))
            
        url = "https://remoteok.com/api"
        if tags:
            url += f"?tags={','.join(tags)}"
            
        # RemoteOK requires a realistic User-Agent
        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"}
        
        try:
            response = httpx.get(url, headers=headers, timeout=15.0)
            response.raise_for_status()
            data = response.json()
            
            # The first item in RemoteOK API is usually a legal notice, jobs start from index 1
            if len(data) > 1:
                jobs = data[1:]
                for job in jobs:
                    position = job.get("position", "")
                    location = job.get("location", "")
                    
                    # Filter for job title match
                    title_match = True
                    if query.title:
                        title_match = query.title.lower() in position.lower()
                    
                    # Broaden remote location match: if it's empty, "remote", "worldwide", or "anywhere", it's global
                    loc_match = True
                    if query.location:
                        location_lower = location.lower()
                        is_global = not location_lower or "worldwide" in location_lower or "anywhere" in location_lower or "remote" == location_lower
                        loc_match = query.location.lower() in location_lower or is_global
                        
                    if title_match and loc_match:
                        listings.append(JobListing(
                            title=position,
                            company=job.get("company", "Unknown"),
                            location=location if location else "Remote",
                            url=job.get("url", ""),
                            platform="RemoteOK",
                            posted_date=job.get("date", ""),
                            description_snippet=job.get("description", "")[:200]
                        ))
        except Exception as e:
            print(f"Error fetching from RemoteOK: {e}")
            
        return listings
