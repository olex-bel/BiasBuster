
import re
from urllib.request import urlopen
from bs4 import BeautifulSoup
from typing import Callable

URL_PATTERN = re.compile(
    r'https?://[^\s\]\)>"\']+'
)

def get_url_content(url: str) -> str:
    page = urlopen(url)
    html = page.read().decode('utf-8')
    soup = BeautifulSoup(html, 'html.parser')

    content = soup.find('main')

    if content:
        return content.get_text().strip()
    
    content = soup.find('body')

    if content:
        return content.get_text().strip()
    
    return soup.get_text().strip()

def extract_urls(text: str) -> list[str]:
    return list(dict.fromkeys(URL_PATTERN.findall(text)))

def replace_urls_with_content(text: str, report_status: Callable[[str], None] | None = None) -> str:
    urls = extract_urls(text)

    for _, url in enumerate(urls, 1):
        
        if report_status:
            report_status(f'Downloading {url}...')

        content = get_url_content(url)

        if report_status:
            content_size = len(content) / 1024
            report_status(f'Downloaded {content_size:.1f} KB.')

        replacement = f" {content} "

        text = text.replace(url, replacement)

    return text
