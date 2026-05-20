import re
import feedparser
from datetime import datetime
from bs4 import BeautifulSoup
from backend.parser.base import BaseParser
from typing import List, Dict, Any
from email.utils import parsedate_to_datetime

class BailianParser(BaseParser):
    def parse(self, content: str) -> List[Dict[str, Any]]:
        feed = feedparser.parse(content)
        results = []
        
        for entry in feed.entries:
            title = entry.get("title", "")
            description = entry.get("description", "")
            
            if "下线" in title or "下线" in description:
                try:
                    pub_time = parsedate_to_datetime(entry.get("published", ""))
                except Exception:
                    pub_time = datetime.now()
                    
                item = {
                    "title": title,
                    "source_url": entry.get("link", ""),
                    "raw_content": description,
                    "publish_time": pub_time,
                    "models": self._extract_models(title + "\n" + description)
                }
                results.append(item)
                
        return results

    def _extract_models(self, text: str) -> List[Dict[str, str]]:
        # This regex depends on the actual format of Bailian announcements.
        # Here we provide a simple fallback or heuristic.
        # Example: 'xxx模型将于2026年5月20日下线'
        models = []
        # Pattern to match 'xxx模型' and 'yyyy-mm-dd' or 'yyyy年mm月dd日'
        soup = BeautifulSoup(text, 'html.parser')
        clean_text = soup.get_text()
        
        # Example naive extraction (can be improved with AI Parser later)
        # Assuming the text contains something like "model-name模型将于..."
        pattern = r"([a-zA-Z0-9_\-]+)模型.*?下线"
        date_pattern = r"(\d{4}[年/-]\d{1,2}[月/-]\d{1,2}日?)"
        
        model_matches = re.finditer(pattern, clean_text)
        date_match = re.search(date_pattern, clean_text)
        offline_date = date_match.group(1) if date_match else "未知日期"
        
        for m in model_matches:
            models.append({
                "model_name": m.group(1),
                "offline_date": offline_date
            })
            
        return models

class DoubaoParser(BaseParser):
    def parse(self, content: str) -> List[Dict[str, Any]]:
        # Doubao content parsing. 
        # Note: If doubao content is heavily JS-rendered, this might require Playwright 
        # or an API endpoint discovery instead of raw HTML parsing.
        # Assuming we have the HTML containing tables:
        soup = BeautifulSoup(content, 'html.parser')
        results = []
        
        # In actual Doubao doc, we need to locate the right table.
        # Let's assume there's a table with headers "模型名称" and "下线时间"
        models = []
        tables = soup.find_all('table')
        for table in tables:
            headers = [th.get_text(strip=True) for th in table.find_all('th')]
            if any("模型" in h for h in headers) and any("时间" in h or "日期" in h for h in headers):
                # Found the target table
                # Let's map indexes
                model_idx = -1
                date_idx = -1
                for i, h in enumerate(headers):
                    if "模型" in h:
                        model_idx = i
                    if "时间" in h or "日期" in h or "下线" in h:
                        date_idx = i
                
                if model_idx != -1 and date_idx != -1:
                    rows = table.find_all('tr')
                    for row in rows:
                        cols = row.find_all('td')
                        if len(cols) > max(model_idx, date_idx):
                            models.append({
                                "model_name": cols[model_idx].get_text(strip=True),
                                "offline_date": cols[date_idx].get_text(strip=True)
                            })
                            
        if models:
            results.append({
                "title": "豆包模型下线公告更新",
                "source_url": "https://www.volcengine.com/docs/82379/1350667?lang=zh",
                "raw_content": content[:1000], # store a snippet
                "publish_time": datetime.now(),
                "models": models
            })
            
        return results
