from abc import ABC, abstractmethod
from typing import List
from src.models import JobListing, JobSearchQuery

class BaseExtractor(ABC):
    @abstractmethod
    def extract(self, query: JobSearchQuery) -> List[JobListing]:
        """
        Extract job listings from a platform given a search query.
        
        Args:
            query (JobSearchQuery): The query object containing title and optional location.
            
        Returns:
            List[JobListing]: A list of job listings matching the query.
        """
        pass
