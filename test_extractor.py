
import asyncio

from crawler import crawl_company
from extractor import process_crawl_results


async def main():
    print("Crawling Postman...")

    raw_results = [
        await crawl_company("postman.com")
    ]

    print("Extracting clean content...")

    processed = process_crawl_results(raw_results)

    for company in processed:
        print("\nCOMPANY:", company["domain"])

        for page in company["pages"]:
            print("\nPAGE:", page["title"])
            print("URL:", page["url"])
            print("CHARACTERS:", page["character_count"])
            print("CONTENT PREVIEW:")
            print(page["content"][:500])
            print("-" * 60)


if __name__ == "__main__":
    asyncio.run(main())
