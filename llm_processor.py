
import json
import logging
import re

from groq import Groq
from pydantic import ValidationError

from config import GROQ_API_KEY, GROQ_MODEL
from schemas import CompanyIntelligence

logger = logging.getLogger(__name__)

client = Groq(api_key=GROQ_API_KEY)

# Keep website context small to avoid Groq TPM limits.
MAX_CONTEXT_CHARS = 6000


def prepare_company_context(company):
    """
    Prepare compact context from crawled pages.
    Prioritize useful pages such as About, Team and Contact.
    """

    pages = company.get("pages", [])

    priority_keywords = [
        "about",
        "company",
        "team",
        "leadership",
        "contact",
        "pricing",
        "product"
    ]

    usable_pages = []

    for page in pages:
        if page.get("error") or not page.get("content"):
            continue

        url = page.get("url", "").lower()
        title = page.get("title", "").lower()

        score = sum(
            2 for keyword in priority_keywords
            if keyword in url or keyword in title
        )

        usable_pages.append((score, page))

    # Highest-priority pages first.
    usable_pages.sort(key=lambda item: item[0], reverse=True)

    context_parts = []
    remaining_chars = MAX_CONTEXT_CHARS

    for _, page in usable_pages:
        if remaining_chars <= 0:
            break

        content = re.sub(
            r"\s+",
            " ",
            page.get("content", "")
        ).strip()

        if not content:
            continue

        page_text = (
            f"\nPAGE: {page.get('title', '')}\n"
            f"URL: {page.get('url', '')}\n"
            f"CONTENT: {content}\n"
        )

        page_text = page_text[:remaining_chars]

        context_parts.append(page_text)
        remaining_chars -= len(page_text)

    return "\n".join(context_parts)


def normalize_llm_data(data, domain):
    """
    Normalize the LLM response before Pydantic validation.
    """

    if not isinstance(data, dict):
        raise ValueError("LLM response must be a JSON object")

    data["domain"] = domain

    # Handle alternative field names.
    if "data_confidence_score" not in data:
        data["data_confidence_score"] = data.get(
            "confidence_score",
            data.get("confidence", 0.0)
        )

    if "target_audience" not in data:
        data["target_audience"] = data.get(
            "target_audience_icp",
            ""
        )

    # Normalize contact emails.
    contacts = data.get("contact_points", [])

    if not isinstance(contacts, list):
        contacts = []

    normalized_contacts = []

    for contact in contacts:
        if isinstance(contact, str):
            contact = {"email": contact}

        if isinstance(contact, dict):
            email = contact.get("email", "")
            if isinstance(email, str) and email.strip():
                normalized_contacts.append({"email": email.strip()})

    data["contact_points"] = normalized_contacts

    # Normalize leadership information.
    leaders = data.get("leadership_team", [])

    if not isinstance(leaders, list):
        leaders = []

    normalized_leaders = []

    for leader in leaders:
        if not isinstance(leader, dict):
            continue

        name = leader.get("name", "")

        if not isinstance(name, str) or not name.strip():
            continue

        normalized_leaders.append({
            "name": name.strip(),
            "role": leader.get("role") or leader.get("title"),
            "linkedin_url": (
                leader.get("linkedin_url")
                or leader.get("linkedin")
            )
        })

    data["leadership_team"] = normalized_leaders

    # Normalize list fields.
    for field in ["sources", "missing_information"]:
        if not isinstance(data.get(field), list):
            data[field] = []

    # Record missing information.
    if not data.get("company_overview"):
        data["missing_information"].append(
            "Company overview unavailable"
        )

    if not data.get("target_audience"):
        data["missing_information"].append(
            "Target audience unavailable"
        )

    if not data["contact_points"]:
        data["missing_information"].append(
            "No public contact emails identified"
        )

    if not data["leadership_team"]:
        data["missing_information"].append(
            "No leadership members identified"
        )

    # Validate confidence score.
    try:
        score = float(data.get("data_confidence_score", 0.0))

        if not 0.0 <= score <= 1.0:
            score = 0.0

    except (ValueError, TypeError):
        score = 0.0

    data["data_confidence_score"] = score

    return data


def extract_company_intelligence(company):

    domain = company["domain"]

    context = prepare_company_context(company)

    if not context.strip():
        raise ValueError(
            f"No usable website content found for {domain}"
        )

    prompt = f"""
You are a professional company intelligence research agent.

Analyze the public website content below.

COMPANY DOMAIN:
{domain}

WEBSITE CONTENT:
{context}

Return a JSON object with exactly these fields:

{{
    "company_overview": "Exactly two concise sentences",
    "target_audience": "Ideal customer profile",
    "contact_points": [
        {{"email": "public email address"}}
    ],
    "leadership_team": [
        {{
            "name": "Person's name",
            "role": "Job title",
            "linkedin_url": null
        }}
    ],
    "data_confidence_score": 0.75,
    "missing_information": [],
    "sources": ["Supporting website URL"]
}}

RULES:
1. Include all fields.
2. Never invent facts, emails, names or LinkedIn URLs.
3. Use empty strings and empty lists when information is unavailable.
4. Extract only publicly supported information.
5. Confidence must be between 0.0 and 1.0.
6. Return valid JSON only.
"""

    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "You extract factual company intelligence. "
                    "Never fabricate information. "
                    "Always return valid JSON."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.1,
        max_completion_tokens=1200,
        response_format={"type": "json_object"}
    )

    raw_output = response.choices[0].message.content

    try:
        data = json.loads(raw_output)

        data = normalize_llm_data(data, domain)

        validated = CompanyIntelligence.model_validate(data)

        return {
            "data": validated.model_dump(mode="json"),
            "usage": {
                "prompt_tokens": response.usage.prompt_tokens,
                "completion_tokens": response.usage.completion_tokens,
                "total_tokens": response.usage.total_tokens
            }
        }

    except (
        json.JSONDecodeError,
        ValidationError,
        ValueError
    ) as error:

        logger.exception(
            "LLM processing failed for %s",
            domain
        )

        raise ValueError(
            f"Invalid structured response for {domain}: {error}"
        ) from error
