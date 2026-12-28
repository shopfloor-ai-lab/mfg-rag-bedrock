# ADR 0001: How documents are split into chunks

Date: 2026-12-22
Status: Accepted

## Context
We are building a RAG system that answers questions such as "what must a worker do before servicing a machine" from public manufacturing documents, citing the document and page, or saying it doesn't know. To find the right passage, each piece of text is turned into an embedding and compared with the question. A whole document is too large and covers too many topics to embed as one item, so documents must be split into chunks, and each chunk must keep its document and page so answers can cite them.

## Decision
- Chunk size: ~600 tokens (≈ 2,400 characters), overlap ~100 tokens (≈ 400 characters).
- Chunks never cross a page boundary, so every chunk has exactly one page to cite.
- Tokens are estimated as characters / 4 (no tokenizer yet).
- Near-empty pages (< 200 characters, e.g. covers) are skipped.

## Why
The document is divided into chunks because matching the question across the complete document would be really difficult and costly. We can choose 600 as a starting point
because as a rule of thumb, we take the chunk size as 300-800 so that the context is not lost. We keep the chunk restricted within the page so that citation might be
exact. In English language, the most common token size is 4 so we keep it at 4 without using a tokenizer library. We keep the chunks overlapping so that the context is
not broken while chunking

## Consequences
Page boundaries: a sentence running from one page to the next is split because chunks never cross pages (the price of exact citations). The overlap doesn't help here, since it only works within a page.

Overlap cost: the overlap adds roughly 15–20% more chunks to store and embed. That's a separate cost.

## Revisit when
The first eval run shows retrieval misses caused by chunks that are too big, too small, or split mid-answer.