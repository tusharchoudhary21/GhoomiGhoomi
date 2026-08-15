from abc import ABC, abstractmethod
from typing import List
from src.domain.models import SearchResult


class ISearchService(ABC):
    """Abstract interface (Port) for real-time web search engines."""

    @abstractmethod
    def search(self, query: str, max_results: int = 5) -> List[SearchResult]:
        """
        Execute a search query and return clean search results.

        :param query: The search query string
        :param max_results: Maximum number of search results to retrieve
        :return: List of SearchResult domain objects
        """
        pass
