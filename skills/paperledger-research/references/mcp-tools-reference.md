# PaperLedger MCP Tools Reference

Endpoint: `https://paperledger.my/mcp` (Streamable HTTP, OAuth 2.1 with PKCE `S256` and RFC 7591 dynamic client registration, or Bearer `pl_live_...` API token).

## Supported Academic Indexes (7)

- **OpenAlex** (multidisciplinary)
- **PubMed** (biomedical and clinical literature)
- **Europe PMC** (life sciences and open-access full text)
- **Cochrane Reviews** (systematic reviews)
- **arXiv** (CS, physics, math, quantitative fields)
- **OpenReview** (ML/AI conference papers)
- **Crossref** (DOI metadata and scholarly resolution)

## MCP Tools (8)

| Tool | Required Scope | Cost (Standard) | Key Parameters | Purpose |
| --- | --- | --- | --- | --- |
| `list_ledgers` | `read` | 0 credits | `limit` (1-50, default 20) | List existing research workspaces and paper counts. |
| `discover_papers` | `write`, `spend` | 1 credit | `query`, `domain`, `language`, `min_year`, `topic_slug`, `per_source_limit` | Search, deduplicate, and score papers across the 7 indexes (with optional language filter such as `"auto"`, `"any"`, `"zh"`, `"ja"`, `"ko"`, `"en"`, `"es"`, `"fr"`, `"de"`, `"pt"`, `"ar"`, `"ru"`). Returns top 15 candidates. |
| `list_papers` | `read` | 0 credits | `topic_slug`, `status`, `limit` (1-50) | Inspect candidate and ingested paper metadata in a workspace. |
| `start_read_papers` | `write`, `spend` | 2 credits/paper | `topic_slug`, `paper_ids` (max 10), `limit` | Queue async full-PDF/abstract ingestion jobs and return `job_ids` immediately. |
| `check_read_status` | `read` | 0 credits | `topic_slug`, `job_ids` | Poll async ingestion progress and workspace readiness counts. |
| `search_ledger` | `read` | 0 credits | `topic_slug`, `query`, `top_k` (1-20), `mode`, `rerank` | Search indexed passages and return page-cited excerpts. |
| `ask_ledger` | `spend` | 1 credit | `topic_slug`, `question`, `top_k` (1-24), `paper_ids` | Citation-verified answer grounded strictly in ledger passages. |
| `export_references` | `read` | 0 credits | `topic_slug`, `style`, `paper_ids` | Verbatim bibliography export from verified source metadata. |

Note: Metered actions cost **0 credits** when using BYOK or within the daily Beta allowance.

## Bibliography Export Styles (6)

`apa` (APA 7th), `ieee`, `harvard`, `vancouver`, `bibtex`, `ris`

## Built-in MCP Prompts (3)

| Prompt | Arguments | Workflow |
| --- | --- | --- |
| `find_papers` | `topic`, `count` (default `"10"`), `min_year` | Discover and summarize verified academic papers with DOIs and PDF availability. |
| `literature_review` | `topic`, `style` (default `"apa"`), `min_year` | End-to-end discovery, PDF ingestion, page-cited synthesis, and bibliography export. |
| `export_bibliography` | `topic_slug`, `style` (default `"bibtex"`) | Export verbatim verified citations for a workspace. |
