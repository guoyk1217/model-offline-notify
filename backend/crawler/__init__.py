from backend.crawler.base import RSSCollector, HTMLCollector

def get_collector(crawler_type: str, url: str):
    if crawler_type.lower() == 'rss':
        return RSSCollector(url)
    elif crawler_type.lower() == 'html':
        return HTMLCollector(url)
    else:
        raise ValueError(f"Unknown crawler type: {crawler_type}")
