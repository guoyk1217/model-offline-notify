import re
import feedparser
from datetime import datetime, timedelta, timezone
from bs4 import BeautifulSoup
from backend.parser.base import BaseParser
from typing import List, Dict, Any, Optional
from email.utils import parsedate_to_datetime

class BailianParser(BaseParser):
    def __init__(self, only_recent: bool = False):
        self.only_recent = only_recent

    def parse(self, content: str) -> List[Dict[str, Any]]:
        feed = feedparser.parse(content)
        results = []
        now = datetime.now(timezone.utc)
        one_month_ago = now - timedelta(days=30)

        for entry in feed.entries:
            title = entry.get("title", "")
            description = entry.get("description", "")
            categories = entry.get("tags", [])
            category_names = [cat.get("term", "") for cat in categories]

            is_bailian = "百炼" in title or any("百炼" in c for c in category_names)
            has_offline = "下线" in title or "下线" in description

            if not (is_bailian and has_offline):
                continue

            try:
                pub_time = parsedate_to_datetime(entry.get("published", ""))
                if pub_time is None:
                    pub_time = datetime.now(timezone.utc)
            except Exception:
                pub_time = datetime.now(timezone.utc)

            if self.only_recent and pub_time < one_month_ago:
                continue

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
        models = []
        soup = BeautifulSoup(text, 'html.parser')
        clean_text = soup.get_text()

        offline_date = self._extract_offline_date(clean_text)

        model_names = self._extract_model_names_from_html(soup, clean_text)

        for model_name in model_names:
            models.append({
                "model_name": model_name,
                "offline_date": offline_date
            })

        return models

    def _extract_offline_date(self, text: str) -> str:
        patterns = [
            (r"(\d{4})\s*年\s*(\d{1,2})\s*月\s*(\d{1,2})\s*日", lambda m: f"{m.group(1)}年{int(m.group(2))}月{int(m.group(3))}日"),
            (r"(\d{4}-\d{1,2}-\d{1,2})", lambda m: m.group(1)),
            (r"(\d{4}/\d{1,2}/\d{1,2})", lambda m: m.group(1)),
        ]
        for pattern, formatter in patterns:
            match = re.search(pattern, text)
            if match:
                return formatter(match)
        return "未知日期"

    def _extract_model_names_from_html(self, soup: BeautifulSoup, clean_text: str) -> List[str]:
        model_names = []

        ul_tags = soup.find_all('ul')
        for ul in ul_tags:
            li_tags = ul.find_all('li')
            for li in li_tags:
                li_text = li.get_text(strip=True)
                if not li_text:
                    continue

                extracted = self._extract_model_from_li_text(li_text)
                model_names.extend(extracted)

        if not model_names:
            extracted = self._extract_model_from_text(clean_text)
            model_names.extend(extracted)

        return model_names

    def _extract_model_from_li_text(self, text: str) -> List[str]:
        models = []

        if "：" in text:
            parts = text.split("：", 1)
            if len(parts) == 2:
                content = parts[1]
                individual_models = re.split(r"[，,、\s]+", content)
                for m in individual_models:
                    m = m.strip()
                    if m and self._is_valid_model_name(m):
                        models.append(m)
                return models

        text = text.strip()
        if "系列" in text:
            match = re.match(r"^(.+?)系列(?:快照|模型)?$", text)
            if match:
                base_name = match.group(1).strip()
                if self._is_valid_model_name(base_name):
                    models.append(f"{base_name}-latest")
                return models

        if self._is_valid_model_name(text):
            models.append(text)

        return models

    def _extract_model_from_text(self, text: str) -> List[str]:
        models = []
        pattern = r"([a-zA-Z][a-zA-Z0-9_\-]*)(?:系列)?(?:快照|模型)?(?:将于|进行)?下线"
        matches = re.finditer(pattern, text)
        for m in matches:
            model_name = m.group(1)
            if self._is_valid_model_name(model_name):
                models.append(model_name)
        return models

    def _is_valid_model_name(self, name: str) -> bool:
        if not name or len(name) < 2:
            return False
        if not re.match(r'^[a-zA-Z][a-zA-Z0-9_\-]*$', name):
            return False
        excluded = {'模型', '系列', '快照', '下线', '通知', '公告', '将于', '进行', '处理', '推荐', '替换', '方案', '点击', '查看'}
        if name in excluded:
            return False
        return True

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
