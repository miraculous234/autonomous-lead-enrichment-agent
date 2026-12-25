
import re
import trafilatura
from bs4 import BeautifulSoup

from config import MAX_TEXT_CHARS


def clean_text(text):
    """Normalize whitespace and remove unnecessary characters."""
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def extract_clean_content(html):
    """
    Extract meaningful website content from raw HTML.
    Removes scripts, styles, navigation and other boilerplate.
    """
    if not html:
        return ""

    # First try Trafilatura for main content extraction.
    extracted = trafilatura.extract(
        html,
        output_format="txt",
        include_comments=False,
        include_tables=True,
        include_links=True,
        favor_precision=True
    )

    # Fallback to BeautifulSoup if extraction is unsuccessful.
    if not extracted:
        soup = BeautifulSoup(html, "html.parser")

        for element in soup([
            "script", "style", "svg", "noscript",
            "iframe", "nav", "footer", "header"
        ]):
            element.decompose()

        extracted = soup.get_text(separator=" ", strip=True)

    return clean_text(extracted)[:MAX_TEXT_CHARS]


def process_crawl_results(crawl_results):
    """Convert crawled HTML pages into clean text records."""
    processed_companies = []

    for company in crawl_results:
        processed_pages = []

        for page in company.get("pages", []):
            text = extract_clean_content(
                page.get("html", "")
            )

            processed_pages.append({
                "url": page.get("url"),
                "title": page.get("title"),
                "status": page.get("status"),
                "error": page.get("error"),
                "content": text,
                "character_count": len(text)
            })

        processed_companies.append({
            "domain": company["domain"],
            "pages": processed_pages,
            "pages_visited": company.get("pages_visited", 0)
        })

    return processed_companies
