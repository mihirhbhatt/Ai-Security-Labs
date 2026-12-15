# Lab 3 — Worked Example System: "SupportFlow AI"

Use this system for the guided threat model in `README.md`, then re-run the same method on your own idea.

## What it is
A customer-support copilot embedded in a SaaS product. Customers chat with it; it answers from a knowledge base, looks up their tickets/orders, and can take actions.

## Components & data flows

```
                         ┌──────────── TRUST BOUNDARY: Internet ────────────┐
                         │                                                    │
  Customer ──chat──▶  [1 Web/App Frontend] ──▶ [2 API Gateway] ──auth──▶ IdP (OIDC)
                                                    │
                                                    ▼
                                              [3 Agent Orchestrator]
                                                │      │        │
                       ┌────────────────────────┘      │        └──────────────────┐
                       ▼                               ▼                           ▼
              [4 LLM API (external)]          [5 Tool Layer]              [6 RAG Pipeline]
                       ▲                               │                           │
                       │ prompts                       ├──▶ [7 CRM/Ticket API]     [8 Vector DB]
                       │                               ├──▶ [9 Email Service]      [10 Doc Ingestion]
                       └───────────────────────────────┘        (send mail)        (PDFs, web crawl)
                         tool results + retrieved chunks                 ▲
                                                                           │
                                                              Staff upload docs / public web
```

## Inventory

| # | Component | Trust level | Sensitive things |
|---|---|---|---|
| 1 | Web/App Frontend | Untrusted input | Session cookies |
| 2 | API Gateway | — | Rate limits, auth enforcement |
| 3 | Agent Orchestrator | Trusted core | System prompt, all tool credentials, conversation history |
| 4 | LLM API (external vendor) | Semi-trusted | Receives prompts incl. retrieved customer data |
| 5 | Tool Layer | Trusted | The *only* path to real-world actions |
| 6 | RAG Pipeline | Semi-trusted | Embeddings, retrieved chunks |
| 7 | CRM/Ticket API | Trusted data | Customer PII, tickets, orders |
| 8 | Vector DB | Trusted data | Knowledge base + customer docs |
| 9 | Email Service | Trusted, dangerous | Ability to send as the company |
| 10 | Doc Ingestion | **Untrusted input** | Staff-uploaded PDFs, crawled web pages |

## Actors
- **Customer** (authenticated, own data only)
- **Support staff** (can upload docs — trusted-ish, but accounts get compromised)
- **External attacker** (no account; can also be a malicious customer or a compromised staff account)
- **Malicious content author** (anyone whose web page/PDF gets ingested)
- **Rogue/compromised MCP/tool server** (preview of Lab 5)
- **Insider / curious employee**

## Capabilities given to the model (agency!)
- Read any ticket/order **by ID passed in tool args**
- Send email to any address in tool args
- Retrieve chunks from the whole knowledge base (no per-customer filter initially!)
- Browse ingested web content

>  Spot the lethal trifecta already: untrusted text (docs/web/chat) + sensitive access (CRM, all tickets) + outbound channel (email). Lab 3's job is to make that visible on paper *before* it becomes an incident.
