
import asyncio
from crawler import crawl_company


async def main():
    result = await crawl_company("postman.com")

    print("\nCOMPANY:", result["domain"])
    print("PAGES VISITED:", result["pages_visited"])

    for page in result["pages"]:
        print("\nURL:", page["url"])
        print("TITLE:", page["title"])
        print("STATUS:", page["status"])
        print("ERROR:", page["error"])


if __name__ == "__main__":
    asyncio.run(main())
