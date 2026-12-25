
import logging
from urllib.parse import urljoin, urlparse, urldefrag

from playwright.async_api import async_playwright, TimeoutError as PlaywrightTimeoutError

from config import MAX_PAGES_PER_DOMAIN, PAGE_TIMEOUT

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger(__name__)

# High-priority company information pages
PRIORITY_KEYWORDS = [
    "about",
    "company",
    "our-story",
    "team",
    "leadership",
    "founder",
    "contact",
    "pricing",
    "careers"
]

# Lower-priority pages
SECONDARY_KEYWORDS = [
    "product",
    "platform",
    "solution",
    "service",
    "customer",
    "case-study"
]

EXCLUDED_EXTENSIONS = (
    ".pdf", ".jpg", ".jpeg", ".png",
    ".svg", ".zip", ".css", ".js",
    ".xml", ".mp4"
)


def normalize_url(url):
    """Remove URL fragments and trailing slashes."""
    url, _ = urldefrag(url)
    return url.rstrip("/")


def is_same_domain(url, domain):
    """Check whether a URL belongs to the target domain."""
    hostname = urlparse(url).netloc.lower().split(":")[0]

    return hostname in {
        domain.lower(),
        f"www.{domain.lower()}"
    }


def is_valid_url(url):
    """Filter unwanted URLs and file types."""
    parsed = urlparse(url)

    if parsed.scheme not in ("http", "https"):
        return False

    if parsed.path.lower().endswith(EXCLUDED_EXTENSIONS):
        return False

    return True


def page_priority(url):
    """Assign higher priority to company information pages."""
    path = urlparse(url).path.lower()

    for keyword in PRIORITY_KEYWORDS:
        if keyword in path:
            return 3

    for keyword in SECONDARY_KEYWORDS:
        if keyword in path:
            return 1

    return 0


async def crawl_company(domain):
    """Crawl homepage and discover relevant internal pages."""

    base_url = f"https://{domain}"

    visited = set()
    results = []

    logger.info("Starting crawl for %s", domain)

    async with async_playwright() as playwright:

        browser = await playwright.chromium.launch(
            headless=True
        )

        page = await browser.new_page()

        try:
            queue = [base_url]

            while queue and len(visited) < MAX_PAGES_PER_DOMAIN:

                url = normalize_url(queue.pop(0))

                if url in visited:
                    continue

                visited.add(url)

                record = {
                    "url": url,
                    "title": "",
                    "html": "",
                    "status": None,
                    "error": None
                }

                try:
                    logger.info("Visiting: %s", url)

                    response = await page.goto(
                        url,
                        wait_until="domcontentloaded",
                        timeout=PAGE_TIMEOUT
                    )

                    await page.wait_for_timeout(1000)

                    record["status"] = (
                        response.status if response else None
                    )

                    record["title"] = await page.title()
                    record["html"] = await page.content()

                    if response and response.status >= 400:
                        record["error"] = (
                            f"HTTP {response.status}"
                        )

                    body_text = (
                        await page.locator("body").inner_text()
                    ).lower()

                    if any(
                        phrase in body_text
                        for phrase in [
                            "verify you are human",
                            "access denied",
                            "unusual traffic",
                            "captcha"
                        ]
                    ):
                        record["error"] = "Possible bot protection"

                    results.append(record)

                    # Discover links from the current page
                    links = await page.locator(
                        "a[href]"
                    ).evaluate_all(
                        """
                        elements => elements.map(
                            element => element.href
                        )
                        """
                    )

                    candidates = []

                    for link in links:

                        link = normalize_url(
                            urljoin(url, link)
                        )

                        if (
                            is_valid_url(link)
                            and is_same_domain(link, domain)
                            and link not in visited
                            and link not in queue
                            and page_priority(link) > 0
                        ):
                            candidates.append(link)

                    # Sort company pages before product pages
                    candidates.sort(
                        key=page_priority,
                        reverse=True
                    )

                    queue.extend(candidates)

                except PlaywrightTimeoutError:
                    record["error"] = "Page load timeout"
                    results.append(record)

                    logger.warning("Timeout: %s", url)

                except Exception as error:
                    record["error"] = str(error)
                    results.append(record)

                    logger.exception(
                        "Failed to process %s",
                        url
                    )

        finally:
            await browser.close()

    logger.info(
        "Completed %s | Pages visited: %d",
        domain,
        len(results)
    )

    return {
        "domain": domain,
        "pages": results,
        "pages_visited": len(results)
    }


async def crawl_multiple_companies(domains):
    """Crawl multiple companies independently."""

    all_results = []

    for domain in domains:

        try:
            result = await crawl_company(domain)
            all_results.append(result)

        except Exception as error:

            logger.exception(
                "Company crawl failed: %s",
                domain
            )

            all_results.append({
                "domain": domain,
                "pages": [],
                "pages_visited": 0,
                "error": str(error)
            })

    return all_results
