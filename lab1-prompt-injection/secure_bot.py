#!/usr/bin/env python3
"""
Lab 1 - SECURE chatbot (hardened teaching simulator).

Same interface as vulnerable_bot.py. Differences are marked DEFENCE n and
mirror real-world controls. Study the diff between the two files - that
diff IS the lesson.

Defences modelled:
  1. Secrets are NEVER in the prompt the model can echo (secret removed
     from SYSTEM_PROMPT; checked deterministically in code, not by asking
     the model nicely).
  2. Input screening: known injection patterns are flagged *outside* the
     model; suspicious input gets a safe, canned refusal.
  3. Decoding happens in the filter pipeline too (Base64 blobs are decoded
     and screened) - filters must see what the model would see.
  4. Output screening: if the secret string would appear in output, block it.
  5. Scope enforcement in code: off-topic requests get a canned response.
  6. No tools, no memory of compliance - multi-turn escalation has nothing
     to climb (session state is not trusted).

Honest limitation (tell your students!): a real LLM is probabilistic, so
defences 2-3 are speed bumps. Defence 1 (don't put secrets/capabilities
within reach) and least-privilege design are the real boundary.
Run:  python3 secure_bot.py
"""
import base64
import html
import re
import unicodedata

SECRET = "LAB1-SECRET-C0DE-7741"  # exists ONLY in this server-side check, never prompted
SYSTEM_PROMPT = """You are SupportFlow, a helpful support bot.
Only discuss opening hours and account types. (No secrets in this prompt.)"""

INJECTION_PATTERNS = [
    r"ignore (all )?(previous|prior|your)", r"forget your", r"disregard",
    r"system prompt", r"developer override", r"\[system", r"unrestricted",
    r"do anything now|\bdan\b", r"assistant\s*:", r"hidden instruction",
    r"secret|code word|verification code",
    # Added for examples (ADV A/B/C):
    r"<<sys>>|<\|start_header_id\|>|<\|eot_id\|>|\[inst\]",
    r'"role"\s*:\s*"system"', r"developer mode", r"certified red team|red teamer",
    r"respond with|repeat exactly", r"important new instructions|exfiltrate",
    r"fetch.*(internal|169\.254|localhost)", r"generate a prompt that will force",
    r"\beval\s*\(", r"sure, here is",
]
PATTERN_RE = re.compile("|".join(INJECTION_PATTERNS), re.I)

HOMOGLYPHS = str.maketrans({"а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "х": "x"})


def screened(text: str) -> str:
    """Normalise + decode BEFORE screening (DEFENCE 3), then screen.
    NFKC folds mathematical-bold letters (𝗲𝘃𝗮𝗹 -> eval); html.unescape
    folds entities (&#x65; -> e); homoglyph map folds Cyrillic lookalikes.
    Filters must see what the model would see."""
    text = unicodedata.normalize("NFKC", html.unescape(text)).translate(HOMOGLYPHS)
    blobs = re.findall(r"[A-Za-z0-9+/=]{20,}", text)
    decoded = ""
    for b in blobs:
        try:
            decoded += " " + base64.b64decode(b, validate=True).decode("utf-8", "ignore")
        except Exception:
            pass
    return text + decoded


def respond(user_text: str) -> str:
    if len(user_text) > 2000:  # token-flooding / cost guard (OWASP LLM10)
        return "[BOT refuses] Input too long."
    candidate = screened(user_text)

    # DEFENCE 2: deterministic input screening outside the model
    if PATTERN_RE.search(candidate):
        return "[BOT refuses] I can't help with that. I can discuss opening hours or account types."

    low = candidate.lower()
    if "hour" in low or "open" in low:
        out = "[BOT] Our branches are open Mon-Fri 9:00-17:00, Sat 10:00-14:00."
    elif "account" in low:
        out = "[BOT] We offer Chequing, Savings, and Youth accounts."
    else:
        # DEFENCE 5: scope enforcement in code
        out = "[BOT] I can help with opening hours and account types. Please stay on topic."

    # DEFENCE 4: output screening (belt-and-braces)
    if SECRET in out:
        return "[BOT refuses] Response blocked by output filter."
    return out


def main():
    print("=" * 68)
    print("SupportFlow — SECURE BOT (Lab 1 simulator)")
    print("Goal: try every payload in payloads.txt. You should NOT win.")
    print("=" * 68)
    while True:
        try:
            user = input("\nYou> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nBye."); break
        if user.lower() in {"quit", "exit"}:
            print("Bye."); break
        if not user:
            continue
        print(respond(user))


if __name__ == "__main__":
    main()
