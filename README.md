# mfg-rag-bedrock

Ask questions about public manufacturing documents (machine-safety guides, smart-manufacturing
standards) and get short answers with citations to the exact document and page.
Built on AWS Bedrock in an EU region, with an eval set that measures how often the answers are right.

## Why this exists
Service engineers and quality teams lose time searching long PDFs. This project shows how to build
a cited question-answering system over manufacturing documents, and, more importantly, how to
measure whether it can be trusted.

## Corpus
13 publicly available PDFs: OSHA machine-safety guides and NIST Advanced Manufacturing Series
reports. Full list with links in [docs/SOURCES.md](docs/SOURCES.md).
PDFs are downloaded by a script, not committed.
Ingested: 13 documents, 574 pages (38 near-empty pages skipped) → 
785 chunks of ~600 tokens with 100-token overlap, never crossing a page. See [ADR 0001](docs/adr/0001-chunking.md).

## Architecture (planned)
1. **Ingest**: PDF → text per page → chunks of ~600 tokens with ~100 overlap, keeping document and page.
2. **Embed and index**: a Bedrock embedding model; a local FAISS index to start.
3. **Retrieve**: top-5 chunks for a question (hybrid keyword + vector search later).
4. **Answer**: a Bedrock chat model answers only from the retrieved chunks, cites document + page,
   and says "I don't know" when the chunks don't contain the answer.

## Eval plan
- `evals/questions.jsonl`: 30 questions, each with an expected answer and its source document + page.
- Metrics: answer correctness, citation correctness (right doc + page), and "I don't know" when it should.
- Every change to chunking, retrieval or prompts is re-scored, and results are logged below.

## Results
| Date | Change | Correct | Right citation | Notes |
|---|---|---|---|---|
| — | baseline | — | — | not run yet |

## Cost
- 22 Dec 2026, `src/hello_bedrock.py` (eu-central-1): embedding 10 tokens (Titan Text Embeddings V2);
  chat 13 in / 34 out (Nova Lite, EU inference profile) ≈ $0.0000118 per run.
  Prices: list prices as of Dec 2026; confirm on the AWS Bedrock pricing page.

## Decisions
Key choices and why (chunk size, embedding model, region, index) are recorded in `docs/adr/`.