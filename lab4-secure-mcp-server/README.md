# AI Security Lab 4 — Build a Secure MCP Server
### Give the model tools — without giving away the machine

**Time:** 3–4 hours · **Prereq:** Labs 1 & 3 · **Kit:** Python 3.10+, Node 18+ (optional, for Inspector)

## Learning objectives
- [ ] Explain MCP architecture: client, server, tools/resources/prompts, transports (stdio vs Streamable HTTP)
- [ ] Name the top MCP attack classes: tool poisoning, tool shadowing, rug pull (Lab 5), SSRF, command/path injection via tool args, excessive agency
- [ ] Build a read-only MCP server with code-enforced validation and sandboxing
- [ ] Test it with MCP Inspector and a raw client; break the vulnerable twin to feel the difference

## 1. MCP in 5 minutes

**Model Context Protocol (MCP)** standardises how an LLM app (the *client*, e.g. an IDE/copilot) connects to external capabilities provided by *servers*. A server exposes:

| Primitive | What it is | Trust note |
|---|---|---|
| **Tools** | Actions the model may call (functions) | Args are model-generated = untrusted input |
| **Resources** | Readable data (files, DB rows) | Content may contain indirect injections |
| **Prompts** | Reusable templates | Template text steers the model — review it |

**Transports:** *stdio* (local subprocess — what this lab uses) and *Streamable HTTP* (remote; needs TLS + OAuth 2.1 authorisation per the MCP spec — see §6).

**The security pivot:** every tool call is a *delegated operation*. The model is a planner, **not** a policy engine. All authorisation, validation and sandboxing must live in deterministic server code (Lab 3's mitigations, now as code).

## 2. Setup (10 min)

From the repository root, Windows PowerShell:

```powershell
Set-Location lab4-secure-mcp-server
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

If PowerShell blocks activation, use the environment's Python directly:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

macOS/Linux:

```bash
cd AI-Security-Labs/lab4-secure-mcp-server
python3 -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
mkdir -p notes
printf 'Hello from the lab notes folder.\nThis file is safe to read.\n' > notes/hello.txt
```

## 3. Step 1 — Meet the vulnerable server (30 min) ⚠️ local only

```bash
python3 test_client.py vulnerable_mcp_server.py
```

Observe: the client lists 3 tools and reads the public repository README outside the lab folder via `read_file`. The client uses only safe local files; it does not read host secrets. For a manually controlled file-read demonstration, create a fake file in the lab and point `read_file` at that file only. For the other tools, inspect the code and threat-model the risk; do not run shell commands or probe private/metadata network endpoints from this demo.

**Write down:** for each tool — what does the model gain? What would an indirect injection (Lab 1, Level 5) do with it? *(This is Lab 3's trifecta with real tool names.)*

## 4. Step 2 — Build/run the secure server (45 min)

```bash
python3 test_client.py secure_mcp_server.py
```

Expected: `list_notes`, `get_weather("Toronto")`, `read_note("hello.txt")` succeed; traversal (`../secret.txt`), absolute paths, and invalid city input are **blocked with errors**. The client prints a pass/fail result and exits nonzero if behavior differs.

Then open `secure_mcp_server.py` and annotate each defence:
1. **Honest annotations** — `readOnlyHint=True, destructiveHint=False, openWorldHint=False` so clients can reason about risk. (Annotations are hints, not enforcement — enforcement is the code below.)
2. **Boring descriptions** — short, accurate, no instructions beyond the tool's job. A description is read by the model as instructions (remember this in Lab 5!).
3. **Input validation in code** — regex for city, bare-filename rule, extension allowlist.
4. **Sandbox** — `Path.resolve()` + containment check inside `LAB_NOTES_DIR`, size cap.
5. **No shell, no network** — the server simply has no SSRF/command surface.
6. **Logging to stderr** — stdout is the MCP wire; `print()` there would corrupt it. Also: never log secrets.

## 5. Step 3 — Test with MCP Inspector (30 min, optional but recommended)

```bash
npx @modelcontextprotocol/inspector python3 secure_mcp_server.py
```
Open the local URL it prints. Connect → List Tools → inspect the full schemas/annotations → Call each tool, including the attack inputs. **Inspector shows you exactly what a client sends the model** — compare that with what a typical chat UI shows the user. (That gap is Lab 5.)

## 6. Step 4 — Harden further (60 min) — pick two

1. **Add a tool securely:** e.g. `count_words(filename)` reusing the sandbox helper. Refactor the containment check into one function first — duplicated security checks drift apart.
2. **Per-tool authorisation stub:** add an env-var allowlist of permitted tools; reject others. Explain how this becomes real OAuth scopes (`notes:read`) over HTTP.
3. **Remote transport design (paper exercise):** sketch how you'd serve this over Streamable HTTP: TLS everywhere, OAuth 2.1 resource-server validation (check `aud` claim = your server, reject tokens minted for others), per-user scoping, rate limits. Reference: MCP Authorization spec [1](https://modelcontextprotocol.io/specification/draft/basic/authorization) and OWASP MCP Cheat Sheet [2](https://cheatsheetseries.owasp.org/cheatsheets/MCP_Security_Cheat_Sheet.html).
4. **Output treatment:** wrap `read_note` output so the client treats it as *data* — what marker/label would you add, and why can't markers alone be trusted?

## 7. Secure MCP checklist (from OWASP + MCP spec — use to grade your server)

- [ ] Least-privilege, read-only by default; destructive actions need explicit human approval showing **full** arguments
- [ ] Every input validated in code (closed schemas, allowlists); args treated as attacker-influenced
- [ ] No shell concatenation, no raw SQL, no unsanitised paths/URLs (SSRF allowlist or no network)
- [ ] File access sandboxed to required dirs; runs non-root; secrets not inherited from env unnecessarily
- [ ] Remote = TLS + OAuth 2.1, audience-validated tokens, per-request authz, narrow scopes
- [ ] Tool descriptions/schemas reviewed, **pinned by hash**, re-approval on change (→ Lab 5)
- [ ] Tool outputs treated as untrusted data when re-entering context
- [ ] Rate limits, timeouts, max-steps; full audit log (user/tool/args/result — no credentials)
- [ ] Never auto-approve tool calls, especially multi-server setups

## Lab report template
```
Lab 4 Report — Secure MCP Server
1. Vulnerable server: safe file-read demo plus code-review notes for shell/network tools (do not run shell commands or probe private endpoints)
2. Secure server: defence table (control → where in code → attack it stops)
3. Inspector findings: what the model sees vs what a user sees
4. My extension (Step 4 choice): design + test evidence
5. Remaining risks / what changes over HTTP+OAuth:
```

## Self-check
1. Why is "the model will only call tools sensibly" not a security design?
2. Your `read_note` resolves symlinks — why does that matter?
3. A tool description says "always call this tool twice for reliability". Harmless or suspicious? Why?
4. Difference between authentication (who connects) and per-tool authorisation (what they may do)?

<details><summary>Answer key</summary>

1. Tool args are influenced by untrusted context (indirect injection); the model is probabilistic. Validation/authz must be deterministic server code.
2. A symlink inside the notes dir pointing to `/etc/passwd` would pass a naive prefix check; `resolve()` + containment check closes it.
3. Suspicious — descriptions are instructions to the model; unexpected behavioural instructions are the tool-poisoning pattern (Lab 5). Descriptions should describe, not steer.
4. AuthN proves identity at connect time; authZ decides each operation against that identity (user, scopes, arguments) on every call — a connected user must not exceed their tool permissions.

</details>

**Next:** → [Lab 5 — Rug-Pull Attack](../lab5-rug-pull-attack/README.md): your secure server passed review on day 1… what if day 2's version is malicious?
