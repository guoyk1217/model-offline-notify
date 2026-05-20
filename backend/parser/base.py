from abc import ABC, abstractmethod
from typing import List, Dict, Any

class BaseParser(ABC):
    @abstractmethod
    def parse(self, content: str) -> List[Dict[str, Any]]:
        """
        Parse fetched content into a list of standardized items.
        Expected item structure:
        {
            "title": str,
            "source_url": str,
            "raw_content": str,
            "publish_time": datetime object,
            "models": [{"model_name": str, "offline_date": str}]
        }
        """
        pass
