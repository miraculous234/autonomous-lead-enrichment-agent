
import asyncio
import json
import logging
from pathlib import Path

import pandas as pd

from config import TARGET_COMPANIES
from crawler import crawl_multiple_companies
from extractor import process_crawl_results
from llm_processor import extract_company_intelligence
from cost_tracker import save_cost_report


OUTPUT_DIR = Path("outputs")
OUTPUT_DIR.mkdir(exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger(__name__)


async def main():

    final_results = []
    usage_records = []

    print("\n" + "=" * 60)
    print("AUTONOMOUS LEAD ENRICHMENT AGENT")
    print("=" * 60)

    # STEP 1: Crawl all companies
    print("\nSTEP 1: Crawling company websites...")

    raw_results = await crawl_multiple_companies(
        TARGET_COMPANIES
    )

    # STEP 2: Extract clean text
    print("\nSTEP 2: Cleaning website content...")

    processed_results = process_crawl_results(
        raw_results
    )

    # STEP 3: LLM extraction
    print("\nSTEP 3: Extracting company intelligence...")

    for company in processed_results:

        domain = company["domain"]

        print(f"\nProcessing: {domain}")

        try:
            result = extract_company_intelligence(company)

            intelligence = result["data"]
            usage = result["usage"]

            final_results.append(intelligence)

            usage_records.append({
                "domain": domain,
                **usage
            })

            print("Extraction successful!")
            print(
                "Confidence:",
                intelligence["data_confidence_score"]
            )

        except Exception as error:

            logger.exception(
                "Enrichment failed for %s",
                domain
            )

            final_results.append({
                "domain": domain,
                "company_overview": "",
                "target_audience": "",
                "contact_points": [],
                "leadership_team": [],
                "data_confidence_score": 0.0,
                "missing_information": [
                    "Company enrichment failed"
                ],
                "sources": [],
                "error": str(error)
            })

    # STEP 4: Save JSON
    json_path = OUTPUT_DIR / "output.json"

    with open(
        json_path,
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(
            final_results,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\nJSON saved:", json_path)

    # STEP 5: Save CSV
    csv_rows = []

    for item in final_results:

        csv_rows.append({
            "domain": item.get("domain"),
            "company_overview": item.get("company_overview"),
            "target_audience": item.get("target_audience"),
            "contact_emails": ", ".join(
                contact.get("email", "")
                for contact in item.get("contact_points", [])
            ),
            "leadership_team": json.dumps(
                item.get("leadership_team", []),
                ensure_ascii=False
            ),
            "confidence_score": item.get(
                "data_confidence_score"
            ),
            "sources": ", ".join(
                item.get("sources", [])
            ),
            "error": item.get("error", "")
        })

    pd.DataFrame(csv_rows).to_csv(
        OUTPUT_DIR / "output.csv",
        index=False,
        encoding="utf-8-sig"
    )

    print("CSV saved:", OUTPUT_DIR / "output.csv")

    # STEP 6: Save token usage
    save_cost_report(usage_records)

    print("Cost report saved:", OUTPUT_DIR / "cost_report.json")

    print("\n" + "=" * 60)
    print("PROJECT EXECUTION COMPLETED")
    print("=" * 60)

    print("Companies processed:", len(final_results))
    print(
        "Successful:",
        sum(1 for item in final_results if not item.get("error"))
    )
    print(
        "Failed:",
        sum(1 for item in final_results if item.get("error"))
    )


if __name__ == "__main__":
    asyncio.run(main())
