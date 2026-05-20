import requests
from abc import ABC, abstractmethod

class BaseCollector(ABC):
    def __init__(self, url: str):
        self.url = url
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }

    @abstractmethod
    def fetch(self) -> str:
        pass

class HTMLCollector(BaseCollector):
    def fetch(self) -> str:
        response = requests.get(self.url, headers=self.headers, timeout=15)
        response.raise_for_status()
        return response.text

class RSSCollector(BaseCollector):
    def fetch(self) -> str:
        response = requests.get(self.url, headers=self.headers, timeout=15)
        response.raise_for_status()
        return response.text
