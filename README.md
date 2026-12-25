# autonomous-lead-enrichment-agent
# Autonomous Lead Enrichment Agent

An AI-powered company research and lead enrichment system built using Python, Playwright, Groq LLM, and Pydantic. The agent automatically crawls company websites, extracts useful information, and generates structured company intelligence in JSON and CSV formats.

## Project Overview

The Autonomous Lead Enrichment Agent accepts a list of company domains and automatically:

- Visits company websites using browser automation.
- Discovers relevant pages such as About, Company, Contact, Pricing, and Careers.
- Extracts clean website text while removing unnecessary HTML elements.
- Uses an LLM to identify company information.
- Validates extracted information using Pydantic.
- Generates structured JSON and CSV reports.
- Tracks token usage and provides a cost report.
- Handles website failures and individual company processing errors without stopping the entire batch.

## Companies Tested

The project was executed against the following three domains:

| Company | Domain |
|---|---|
| Postman | https://postman.com |
| Supabase | https://supabase.com |
| Vapi | https://vapi.ai |

**Execution result:** 3 successful, 0 failed.

## Technology Stack

- **Python** – Core programming language
- **Playwright** – Browser automation and website crawling
- **BeautifulSoup4** – HTML parsing
- **Trafilatura** – Clean website content extraction
- **Groq API** – LLM-powered company intelligence extraction
- **Pydantic** – Structured output validation
- **Pandas** – CSV report generation
- **Python-dotenv** – Environment variable management
- **Tenacity** – Retry utilities

## Project Architecture

```text
autonomous-lead-enrichment-agent/
│
├── main.py
├── config.py
├── crawler.py
├── extractor.py
├── llm_processor.py
├── schemas.py
├── cost_tracker.py
│
├── outputs/
│   ├── output.json
│   ├── output.csv
│   └── cost_report.json
│
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## How It Works

The system follows a modular processing pipeline:

1. **Input:** Accepts multiple company domains.
2. **Website crawling:** Playwright visits company websites and discovers relevant internal pages.
3. **Content extraction:** Trafilatura and BeautifulSoup remove unnecessary HTML and extract readable text.
4. **Context preparation:** Relevant website information is selected and shortened to reduce LLM token consumption.
5. **LLM processing:** Groq analyzes the collected content and generates structured company intelligence.
6. **Validation:** Pydantic validates the generated output.
7. **Output generation:** Results are saved as JSON and CSV files.
8. **Cost tracking:** Token usage is recorded for each company.

## Extracted Intelligence

The agent generates the following information:

| Field | Description |
|---|---|
| Company Domain | Website domain |
| Company Overview | Two-sentence company description |
| Target Audience | Ideal customer profile |
| Contact Points | Publicly available generic email addresses |
| Leadership Team | Publicly discoverable names and roles |
| LinkedIn URLs | Public LinkedIn profile URLs, when available |
| Confidence Score | Extraction confidence between 0 and 1 |
| Missing Information | Information that could not be identified |
| Sources | Supporting website URLs |

The system does not intentionally invent missing company information. Unavailable information is represented using empty values or missing-information notes.

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/miraculous234/autonomous-lead-enrichment-agent.git
cd autonomous-lead-enrichment-agent
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Install Playwright Chromium

```bash
playwright install chromium
```

### 5. Configure Environment Variables

Create a `.env` file in the project root using `.env.example` as a template.

```env
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=openai/gpt-oss-120b
```

Get an API key from:

https://console.groq.com/keys

**Important:** Never upload your `.env` file or expose your API key publicly.

### 6. Run the Project

```bash
python main.py
```

## Output Files

After execution, the system generates:

### output.json

Contains structured company intelligence for each processed company.

### output.csv

Contains company intelligence in tabular format for easy analysis.

### cost_report.json

Contains token usage information, including:

- Prompt tokens
- Completion tokens
- Total tokens
- Estimated API cost, when verified pricing is configured

## Error Handling and Reliability

The project includes:

- Individual company-level exception handling.
- Website timeout handling.
- Failed-page handling.
- Missing-content detection.
- Structured response validation.
- Empty-field normalization.
- Context size reduction to manage LLM token limits.

A failure while processing one company should not prevent the remaining companies from being processed.

## Limitations

- Website crawling is limited to a configured number of pages.
- Some websites may restrict automated browsing.
- JavaScript-rendered content may vary between websites.
- Leadership information and public contact emails may not be available on every website.
- LinkedIn information is included only when discoverable from the collected sources.
- Confidence scores are model-generated estimates and should be reviewed.
- API usage is subject to the provider's rate limits.

## Future Improvements

- External search integration for discovering leadership LinkedIn profiles.
- More intelligent dynamic page discovery.
- Improved token-aware context selection.
- Retry mechanisms and exponential backoff for API failures.
- Additional LLM provider support.
- More accurate confidence scoring and source-level verification.
- Deployment as a web application using Streamlit or FastAPI.

## Author

**GitHub:** https://github.com/miraculous234

## Project

Autonomous Lead Enrichment Agent — An AI-powered Python application for automated company research, website crawling, and structured intelligence extraction.



