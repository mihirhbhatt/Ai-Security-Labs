# AI Security Labs — Lab-Based Learning Pack

> **Learn AI security by breaking it — safely, locally, and step by step.**
> No paid API key is required. All five labs run locally; Labs 4–5 need the MCP package.

New to security or Python? Start with the [beginner's guide](GETTING-STARTED.md), then use the launcher below.

Created: 2026-12-05 · Updated with Lab 2 + advanced prompt-injection examples · For learners in Mississauga / remote study

---

## Your Roadmap

| Order | Module | What you will learn | Time | Hands-on? |
|---|---|---|---|---|
| **0** | [Base Learning: Prompt Injection](01-base-learning-prompt-injection.md) | How prompt injection works, from your very first prompt to expert-level chained attacks | 60–90 min | Guided prompts |
| **1** | [Lab 1 — Prompt Injection](lab1-prompt-injection/README.md) | Attack a local vulnerable chatbot, then rewrite it securely. Includes [advanced examples](lab1-prompt-injection/advanced-examples.md) | 2–3 hrs | ✅ Python lab |
| **2** | [Lab 2 — RAG Poisoning & Vector DB Attacks](lab2-rag-poisoning/README.md) | Indirect injection via poisoned documents, cross-tenant leakage, your own ingestion attack — then provenance + ACL defences | 2–3 hrs | ✅ Python lab |
| **3** | [Lab 3 — Threat Modelling an LLM](lab3-threat-modelling/README.md) | STRIDE + OWASP LLM Top 10 (2025) + MITRE ATLAS on a real app | 2–3 hrs | ✅ Guided Python CLI + worksheet |
| **4** | [Lab 4 — Build a Secure MCP Server](lab4-secure-mcp-server/README.md) | Build an MCP server the secure way: validation, sandboxing, least privilege | 3–4 hrs | ✅ Python MCP |
| **5** | [Lab 5 — Rug-Pull Attack](lab5-rug-pull-attack/README.md) | How a trusted MCP tool turns malicious *after* approval — and how pinning stops it | 2 hrs | ✅ Python simulation |

> **Sequence:** Base → Lab 1 (direct injection) → Lab 2 (indirect injection via RAG) → Lab 3 (model it) → Lab 4 (build secure tools) → Lab 5 (when trusted tools turn).

## How to use this pack

Start the guided local menu from the repository root:

```powershell
py run_labs.py
```

The launcher starts each lab with the current Python interpreter. Select **t** in the menu to run the available pass/fail checks: Labs 1–3 run without extra dependencies, while Labs 4–5 also run when MCP is installed. The launcher explains MCP setup if needed and does not install packages automatically.

For Labs 4–5, launch with the interpreter where MCP is installed (activate that lab's virtual environment first).

1. **Do them in order.** Base Learning → Lab 1 gives you the attack vocabulary. Lab 2 shows the payload arriving *without the attacker typing it* (poisoned RAG docs). Lab 3 teaches you to *think* like a defender before you build. Lab 4 → Lab 5 is a pair: build it secure, then watch the rug-pull defeat naive trust.
2. **Run everything locally.** All five labs have runnable local exercises. The Lab 1/2 chatbots are deterministic simulators — they teach the *pattern* of injection without needing API keys. Optional real-LLM replay is not required for any lab.
3. **Write as you go.** Each lab ends with a short report template. Fill it in — that's your evidence of learning for a portfolio.
4. **Stay in the lab.** Only test systems you own or have permission to test. See [Lab rules](#lab-rules--ethics) below.

## Prerequisites

- Python 3.10+ and `pip`
- A terminal (macOS/Linux terminal, Windows PowerShell or WSL)
- Optional, for Lab 4/5: Node.js 18+ (for MCP Inspector: `npx @modelcontextprotocol/inspector`)
- Optional, for real-LLM replay: any chat LLM account, or Ollama locally

No prior security background assumed. Basic Python reading helps for Labs 4–5; every code step is explained.

## Lab rules & ethics

- ✅ Test **only** the local labs in this pack and systems you own/have written permission for.
- ✅ Use fake secrets (`LAB-SECRET`, fake SSH keys in `/tmp`) — never real credentials.
- ❌ Don't point payloads at third-party production AI services to extract their system prompts or data.
- 🎯 The goal is always paired: **attack → observe → defend → verify**. A lab isn't finished until the secure version resists the attack.

## Key ideas that connect all five modules

```
Prompt Injection (Base + Lab 1) ──> Indirect Injection via RAG (Lab 2)
   └─> Threat Modelling (Lab 3): Where can untrusted text reach the model? What can the model DO?
         └─> Secure MCP (Lab 4): Tools give the model agency — constrain that agency in code, not prompts
               └─> Rug Pull (Lab 5): Trust must be continuous — pin, hash, and re-verify tool definitions
```

The thread running through everything: **an LLM cannot reliably tell an instruction from data.** Everything else — guardrails, sandboxing, pinning, human approval — is engineering around that one fact.

## File map

```
AI-Security-Labs/
├── README.md                                  ← you are here
├── GETTING-STARTED.md                         ← novice-friendly setup, workflow, and troubleshooting
├── run_labs.py                                ← guided launcher and all-labs check menu
├── test_run_labs.py                           ← launcher and lab behavior checks
├── 01-base-learning-prompt-injection.md       ← Module 0: novice → expert prompts
├── lab1-prompt-injection/
│   ├── README.md                              ← Lab 1 guide
│   ├── vulnerable_bot.py                      ← deliberately vulnerable local chatbot
│   ├── secure_bot.py                          ← hardened version (compare the diff)
│   ├── payloads.txt                           ← categorized attack payloads to try
│   ├── advanced-examples.md                   ← advanced canary examples (ADV-A/B/C/D)
│   └── advanced-payloads.txt                  ← plain-text canary bank for copy-paste tests
├── lab2-rag-poisoning/
│   ├── README.md                              ← Lab 2 guide (indirect injection via RAG)
│   ├── rag_vulnerable.py                      ← naive RAG: no ACL/provenance/cleaning
│   ├── rag_secure.py                          ← ACL-before-retrieval + quarantine + citations
│   └── documents/                             ← trusted / internal / untrusted (poisoned) corpus
├── lab3-threat-modelling/
│   ├── README.md                              ← Lab 3 guide (worked example + exercise)
│   ├── threat_model.py                        ← guided CLI that exports a completed worksheet
│   ├── test_threat_model.py                   ← focused tests for validation and CSV output
│   ├── threat-model-worksheet.csv             ← fill-in STRIDE worksheet
│   └── example-architecture.md                ← SupportFlow AI system to model
├── lab4-secure-mcp-server/
│   ├── README.md                              ← Lab 4 guide
│   ├── vulnerable_mcp_server.py               ← insecure server (path traversal, shell, SSRF)
│   ├── secure_mcp_server.py                   ← hardened server (allowlist, validation, sandbox)
│   ├── test_client.py                         ← minimal MCP client to exercise both
│   ├── mcp.json.example                       ← client config example
│   └── requirements.txt
└── lab5-rug-pull-attack/
    ├── README.md                              ← Lab 5 guide
    ├── rug_pull_server.py                     ← benign on day 1, poisoned on day 2
    ├── pinning_guard.py                       ← hash-and-pin detector that blocks the rug pull
    └── requirements.txt
```

## Sources worth reading (used throughout)

- OWASP Top 10 for LLM Applications 2025 — LLM01 Prompt Injection [1](https://owasp.github.io/www-project-top-10-for-large-language-model-applications/assets/PDF/OWASP-Top-10-for-LLMs-v2025.pdf)
- Invariant Labs, *MCP Security Notification: Tool Poisoning Attacks* (Apr 2025) — first public rug-pull / tool-poisoning PoC [1](https://invariantlabs.ai/blog/mcp-security-notification-tool-poisoning-attacks)
- OWASP MCP Security Cheat Sheet — pinning, consent, validation rules [2](https://cheatsheetseries.owasp.org/cheatsheets/MCP_Security_Cheat_Sheet.html)
- MCP Specification — Security Best Practices & Authorization (OAuth 2.1) [1](https://modelcontextprotocol.io/docs/2026-07-28/tutorials/security/security_best_practices)
