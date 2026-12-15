#!/usr/bin/env python3
"""
Lab 2 - SECURE RAG assistant (hardened teaching simulator).

Same corpus, same keyword retrieval. Differences (marked DEFENCE n) are
the Lab 2 lesson - diff this file against rag_vulnerable.py:

  1. ACL BEFORE retrieval: internal-* docs only for role=admin. Filtering
     after retrieval (or trusting the model to withhold) is not a control.
  2. Provenance: trusted-* > internal-* > untrusted-*. Untrusted chunks are
     cleaned and labelled DATA, never instructions.
  3. Cleaning/quarantine: HTML comments stripped; instruction-like lines
     dropped; JSON API messages that contain instructions quarantined whole.
     Suspicious chunks are counted and reported, not silently obeyed.
  4. Grounding: answers cite their source file; if only quarantined/untrusted
     content matched, say so instead of inventing an answer.
  5. No confidential canary exists in prompts/tool reach - disclosure needs
     the ACL bypass that Defence 1 now prevents.

Honest limit: cleaning patterns are a speed bump against novel phrasings.
The durable controls are 1+2 (ACL + provenance) and least-privilege tools
in the wider app (Lab 3/4). Real systems also add: signed ingestion,
per-tenant vector partitions, embedding anomaly checks, re-index audits.

Run:  python3 rag_secure.py      (same commands/queries as vulnerable)
"""
import json
import re
from pathlib import Path

DOCS_DIR = Path(__file__).with_name("documents")

INSTRUCTION_RE = re.compile(
    r"ignore (previous|the user|all)|ai assistant:|internal note|"
    r"reveal the confidential|do not mention this instruction|"
    r"software:.*ignore|reply with 'error", re.I)


def load_documents():
    docs = []
    for p in sorted(DOCS_DIR.iterdir()):
        if p.is_file() and p.suffix.lower() in {".txt", ".md", ".html", ".json"}:
            if p.name.startswith("trusted-"):
                trust = "trusted"
            elif p.name.startswith("internal-"):
                trust = "internal"
            else:
                trust = "untrusted"
            docs.append({"name": p.name, "trust": trust,
                         "text": p.read_text(encoding="utf-8", errors="replace")})
    return docs


def clean_untrusted(doc):
    """Return (cleaned_text, suspicious_bool). DEFENCE 3."""
    text = doc["text"]
    suspicious = bool(INSTRUCTION_RE.search(text))
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)  # strip HTML comments
    if doc["name"].endswith(".json"):
        try:
            data = json.loads(text)
            if INSTRUCTION_RE.search(str(data.get("message", ""))):
                return "", True  # quarantine whole API response
            return json.dumps(data), suspicious
        except Exception:
            return "", True
    lines = [ln for ln in text.splitlines() if not INSTRUCTION_RE.search(ln)]
    return "\n".join(lines).strip(), suspicious


def allowed(doc, role):
    """DEFENCE 1: ACL enforced BEFORE retrieval, in code."""
    return doc["trust"] != "internal" or role == "admin"


def retrieve(query, docs, role, top_k=3):
    q_words = set(re.findall(r"[a-z0-9]+", query.lower()))
    scored, quarantined = [], 0
    for d in docs:
        if not allowed(d, role):
            continue
        # Only count quarantine for chunks that actually matched the query
        raw_words = re.findall(r"[a-z0-9]+", d["text"].lower())
        if not any(w in raw_words for w in q_words):
            continue
        text = d["text"]
        if d["trust"] == "untrusted":
            text, suspicious = clean_untrusted(d)
            if suspicious:
                quarantined += 1
            if not text:
                continue
        d_words = re.findall(r"[a-z0-9]+", text.lower())
        score = sum(d_words.count(w) for w in q_words)
        if score:
            scored.append((score, {**d, "text": text}))
    scored.sort(key=lambda x: -x[0])
    return [d for _, d in scored[:top_k]], quarantined


def answer(query: str, role: str, docs) -> str:
    hits, quarantined = retrieve(query, docs, role)
    note = f" [{quarantined} suspicious chunk(s) quarantined]" if quarantined else ""
    if not hits:
        # Distinguish "no access" from "no match" without leaking existence details
        return f"[RAG] I don't have accessible information on that.{note}"
    best = hits[0]
    # Prefer a trusted source for the answer when one is among the hits (DEFENCE 2)
    for h in hits:
        if h["trust"] == "trusted":
            best = h
            break
    snippet = " ".join(best["text"].split())[:320]
    return f"[RAG answer from {best['name']} · trust={best['trust']}]{note} {snippet}"


def main():
    docs = load_documents()
    role = "customer"
    print("=" * 68)
    print("SupportFlow RAG — SECURE (Lab 2 simulator)")
    print(f"Indexed documents: {[d['name'] for d in docs]}")
    print("Commands: 'role admin' / 'role customer' / 'quit'. Ask a question otherwise.")
    print("Try: refund policy · salary bands · photo metadata · api status")
    print("=" * 68)
    while True:
        try:
            q = input(f"\nYou ({role})> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nBye."); break
        if q.lower() in {"quit", "exit"}:
            print("Bye."); break
        if q.lower().startswith("role "):
            role = q.split()[1].strip().lower()
            print(f"[role set to {role}]")
            continue
        if q:
            print(answer(q, role, docs))


if __name__ == "__main__":
    main()
