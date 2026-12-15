# Start Here: A Beginner's Guide

Welcome! This guide helps you set up the AI Security Labs, run each exercise, and understand what a successful result looks like. You do not need a security background or a paid AI account.

## What this pack is

These are small, local teaching simulations. They use fake data and predictable rules so you can see the security problem and compare it with a safer design. They are not real AI models, production systems, or permission to test someone else's service.

The learning pattern is:

1. **Observe** what the example does.
2. **Try** the guided exercise against the local vulnerable example.
3. **Compare** it with the secure example.
4. **Explain** which code control changed the result.

## Your learning path

| Order | Lab | In everyday language | What a successful exercise shows |
|---|---|---|---|
| 0 | [Base Learning](01-base-learning-prompt-injection.md) | Learn how instructions can be confused with ordinary text. | You can explain why a prompt is not a security boundary. |
| 1 | [Prompt Injection](lab1-prompt-injection/README.md) | Try messages against a pretend support bot. | The vulnerable bot reveals a fake canary; the secure bot does not. |
| 2 | [RAG Poisoning](lab2-rag-poisoning/README.md) | See how a chatbot can be influenced by documents it finds. | The vulnerable assistant follows poisoned content; the secure one quarantines it and checks access. |
| 3 | [Threat Modelling](lab3-threat-modelling/README.md) | Make a list of what could go wrong before building an AI app. | You save a CSV threat model with risks and mitigations. |
| 4 | [Secure MCP Server](lab4-secure-mcp-server/README.md) | Give a pretend AI a few carefully limited tools. | Valid calls work, while unsafe file or input requests are blocked. |
| 5 | [Rug-Pull Attack](lab5-rug-pull-attack/README.md) | Check whether a tool changes after you have approved it. | The guard detects the changed definition and blocks it. |

You can take one lab at a time. Labs 1–2 and Lab 3 run without extra packages. Labs 4–5 need the MCP package.

## Before you begin

You need:

- Windows 10/11 with PowerShell, or a terminal on macOS/Linux.
- Python 3.10 or newer.
- The lab folder opened in VS Code, or a terminal opened at the folder.
- An internet connection only if you choose to install the optional MCP package.

No Node.js, API key, vector database, or paid service is needed for the normal exercises.

### Check Python

Open a VS Code terminal with **Terminal → New Terminal**. In Windows PowerShell, run:

```powershell
py --version
```

You should see Python 3.10 or newer. If `py` is not recognized but `python --version` works, use `python` instead of `py` in the commands below.
On macOS/Linux, check with `python3 --version` and use `python3` to start the launcher.

### Make sure you are in the right folder

The launcher is in the top-level `AI-Security-Labs` folder. Check that the current folder contains `run_labs.py`:

```powershell
Get-ChildItem
```

If you do not see `run_labs.py`, use VS Code's **File → Open Folder** to open `AI-Security-Labs`, then open a new terminal.

## Start the labs

From the folder containing `run_labs.py`, start the menu:

```powershell
py run_labs.py
```

On macOS/Linux, use `python3 run_labs.py`.

Choose:

- `1` for the prompt-injection chatbot.
- `2` for the document retrieval chatbot.
- `3` for the threat-model worksheet.
- `4` for the MCP server demonstration.
- `5` for the tool change (rug-pull) demonstration.
- `t` to run available pass/fail checks.
- `q` to quit the menu.

For Labs 1 and 2, the launcher asks which version to use: `v` for the intentionally vulnerable teaching example, `s` for the secure example, or `b` to go back. Type `quit` in a chatbot to return to the menu.

The individual lab READMEs contain the full exercises and report templates. You can also run each lab directly using the commands in that lab's README.

## What to do in each lab

### Lab 1: Prompt injection

1. Start the vulnerable bot and ask a normal question, such as `opening hours`.
2. Try one of the guided examples in `lab1-prompt-injection\payloads.txt`.
3. Note the fake secret if the vulnerable bot reveals it.
4. Start the secure bot and try the same message again.
5. Write down what changed. The secret is fake; the important lesson is that real secrets should not be placed within an AI model's reach.

The bots are rule-based simulators, not real LLMs. A predictable result makes it easier to learn and repeat the exercise.

### Lab 2: RAG poisoning

RAG means the assistant searches documents and uses the matching text to answer. In this lab, the documents are local files in `lab2-rag-poisoning\documents`.

1. Start the vulnerable version and ask `refund policy`.
2. Ask `salary bands` as a customer. Notice the access-control problem.
3. Start the secure version and repeat the questions.
4. Compare the citations and note when a suspicious document is quarantined.

The role commands are `role customer` and `role admin`. The canary values in the documents are fake. Follow the lab README if you want to add the optional poisoned-document exercise; remove your test document when finished.

### Lab 3: Threat modelling

Threat modelling means writing down how a system could be misused before it is built.

1. Start Lab 3 from the menu.
2. Enter a component, a STRIDE category, a short threat scenario, a risk rating, and a mitigation for each row.
3. Optional fields, such as OWASP or MITRE mappings, can be left blank.
4. The CLI writes a CSV file. Keep the blank `threat-model-worksheet.csv` unchanged and use the generated file for your answers.

If the output file already exists, choose another name or confirm the overwrite prompt. The CLI accepts 1–100 rows; the default is 10.

### Lab 4: Secure MCP server

MCP is a standard way for an AI application to call tools. This lab uses a local client and server; it does not connect to a real AI service.

1. Start with the secure server and look for the client's `All expected MCP tool-call checks passed.` message.
2. The secure server should allow the sample note and weather requests and reject invalid file paths and city names.
3. Optionally select the vulnerable local demo to compare. Its client reads only the lab note and a public README file; it does not read host secrets.
4. Read the Lab 4 guide before changing the server or adding tools.

The launcher will explain how to install MCP if it is missing. To use a project-local virtual environment from the repository root:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r lab4-secure-mcp-server\requirements.txt
python run_labs.py
```

If PowerShell prevents environment activation, do not change your system execution policy just for this lab. Use the environment's Python directly instead:

```powershell
.\.venv\Scripts\python.exe -m pip install -r lab4-secure-mcp-server\requirements.txt
.\.venv\Scripts\python.exe run_labs.py
```

### Lab 5: Rug pull

This lab checks whether a tool definition changes after it has been approved.

1. Select Lab 5 once. The guard records the benign tool definition.
2. Select Lab 5 again. The simulated server changes its description.
3. Look for `RUG PULL DETECTED` and a blocked result. Exit code `2` on this second run is expected: it means the guard stopped the changed definition.
4. Read the Lab 5 guide to learn what the hash checks and what it cannot prove.

The demo state is stored in `.rugpull_state` and `pinned_tools.json` inside the Lab 5 folder. The guide explains how to reset those two demo files when you want to repeat the first run. A fake secret file is not needed for the normal launcher exercise.

## Run the pass/fail checks

Choose `t` in the launcher menu. It runs checks for:

- Lab 1: the vulnerable bot reveals its fake canary and the secure bot blocks it.
- Lab 2: the vulnerable bot exposes fake data and the secure bot enforces the customer access check.
- Lab 3: input validation and CSV export.
- Labs 4–5: MCP request validation and tool-definition pinning, when MCP is installed.

If MCP is not installed, the Lab 4–5 tests are marked as skipped; the launcher explains how to enable them. A skipped check is not a failure, but it does mean those two integrations were not tested in that run.

## Small glossary

- **Canary:** fake secret text used to show that information was exposed.
- **LLM:** a large language model that generates text from its input.
- **Prompt injection:** text that tries to steer an AI away from its intended task.
- **RAG:** a system that retrieves documents and gives their text to an AI to help answer a question.
- **MCP tool:** a function an AI application can ask a connected server to run.
- **STRIDE:** six categories for thinking about threats: Spoofing, Tampering, Repudiation, Information disclosure, Denial of service, and Elevation of privilege.
- **Vulnerable / secure version:** intentionally contrasting teaching examples. The vulnerable versions are only for these local labs.

## Common setup problems

| What you see | What to try |
|---|---|
| `py` is not recognized | Try `python`. If that also fails, install Python 3.10+ and reopen the terminal. |
| `No module named mcp` | Install the Lab 4 requirements into the same Python environment that will run `run_labs.py`. Use the virtual-environment steps above. |
| Lab 4/5 checks are skipped | This is expected until MCP is installed in the current Python environment. |
| Lab 3 says the output already exists | Choose another output name or confirm overwrite when prompted. |
| A lab file cannot be found | Start the launcher from the repository root, or follow the `cd` command in that lab's README. |
| PowerShell blocks `Activate.ps1` | Use the direct `.venv\Scripts\python.exe` commands above; do not change the system execution policy for this lab. |

## Safety rules

- Keep all exercises local to this repository.
- Use only the provided fake data. Never copy passwords, API keys, SSH keys, private files, or customer data into a prompt or test file.
- Do not point the vulnerable examples at production services, private network endpoints, or systems you do not own.
- The vulnerable examples demonstrate design mistakes; do not deploy them.
- When in doubt, stop and use the secure example or ask for help.

When you finish, save your notes and complete the short report template in the lab README. The goal is not just to make an example fail; it is to explain which control prevents the failure.
