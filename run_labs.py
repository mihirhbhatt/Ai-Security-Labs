#!/usr/bin/env python3
"""Launch the local AI security labs from a single menu."""

import importlib.util
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LAB1 = ROOT / "lab1-prompt-injection"
LAB2 = ROOT / "lab2-rag-poisoning"
LAB3 = ROOT / "lab3-threat-modelling"
LAB4 = ROOT / "lab4-secure-mcp-server"
LAB5 = ROOT / "lab5-rug-pull-attack"


def choose(prompt: str, options: dict[str, str]) -> str:
    choices = "/".join(options)
    while True:
        value = input(f"{prompt} ({choices}): ").strip().lower()
        if value in options:
            return value
        print(f"Choose one of: {choices}")


def run_script(script: Path, arguments: tuple[str, ...] = ()) -> int:
    if not script.is_file():
        print(f"Lab entry point not found: {script}", file=sys.stderr)
        return 1
    result = subprocess.run(
        [sys.executable, str(script), *arguments],
        cwd=script.parent,
        check=False,
    )
    if result.returncode:
        print(f"Lab exited with status {result.returncode}.")
    return result.returncode


def run_bot_lab(lab_dir: Path, vulnerable: str, secure: str, title: str) -> int:
    mode = choose(f"{title} version", {"v": "vulnerable", "s": "secure", "b": "back"})
    if mode == "b":
        return 0
    script = lab_dir / (vulnerable if mode == "v" else secure)
    return run_script(script)


def run_threat_model() -> int:
    default_output = LAB3 / "threat-model-results.csv"
    entered_path = input(
        f"CSV output path, relative to the repository root (default: {default_output.name}): "
    ).strip()
    output = Path(entered_path) if entered_path else default_output
    if not output.is_absolute():
        output = ROOT / output

    arguments = ["--output", str(output)]
    if output.exists():
        overwrite = choose(
            f"{output} already exists. Replace it?",
            {"y": "yes", "n": "no"},
        )
        if overwrite == "n":
            print("Lab 3 cancelled; the existing file was left unchanged.")
            return 0
        arguments.append("--overwrite")
    return run_script(LAB3 / "threat_model.py", tuple(arguments))


def mcp_available() -> bool:
    if importlib.util.find_spec("mcp") is not None:
        return True
    print("Labs 4 and 5 need the MCP package in this Python environment.")
    print(
        "From the repository root, install it with: "
        r"py -m pip install -r lab4-secure-mcp-server\requirements.txt"
    )
    print("For an isolated setup, follow that lab's virtual-environment instructions.")
    return False


def run_mcp_lab() -> int:
    if not mcp_available():
        return 1
    mode = choose(
        "Lab 4 server",
        {"s": "secure", "v": "vulnerable local demo", "b": "back"},
    )
    if mode == "b":
        return 0
    server = "secure_mcp_server.py" if mode == "s" else "vulnerable_mcp_server.py"
    if mode == "v":
        print("Local-only demo: the client reads the public repository README, not host secrets.")
    return run_script(LAB4 / "test_client.py", (server,))


def run_rug_pull_lab() -> int:
    if not mcp_available():
        return 1
    print("Run this once to pin the benign tool; run it again to detect the simulated change.")
    print("Exit status 2 on the changed definition is the expected blocked result.")
    status = run_script(
        LAB5 / "pinning_guard.py",
        (str(LAB5 / "rug_pull_server.py"),),
    )
    if status == 2:
        print("PASS: the changed tool definition was blocked by the pinning guard.")
        return 0
    return status


def run_checks() -> int:
    if not mcp_available():
        print("Lab 4 and 5 integration checks will be skipped until MCP is installed.")
    checks = (
        (ROOT, "test_run_labs"),
        (LAB3, "test_threat_model"),
    )
    failed = False
    for directory, module in checks:
        result = subprocess.run(
            [sys.executable, "-m", "unittest", "-v", module],
            cwd=directory,
            capture_output=True,
            text=True,
            check=False,
        )
        if result.returncode == 0:
            summary = next(
                (line for line in result.stderr.splitlines() if line.startswith("Ran ")),
                "test suite completed",
            )
            print(f"PASS {module}: {summary}")
        else:
            failed = True
            print(result.stdout, end="")
            print(result.stderr, file=sys.stderr, end="")
            print(f"FAIL {module} (exit {result.returncode})")
    if failed:
        print("One or more lab checks failed.")
    else:
        print("All available lab checks passed.")
    return 1 if failed else 0


def main() -> int:
    actions = {
        "1": ("Lab 1 - Prompt injection", lambda: run_bot_lab(
            LAB1, "vulnerable_bot.py", "secure_bot.py", "Lab 1"
        )),
        "2": ("Lab 2 - RAG poisoning", lambda: run_bot_lab(
            LAB2, "rag_vulnerable.py", "rag_secure.py", "Lab 2"
        )),
        "3": ("Lab 3 - Threat modelling", run_threat_model),
        "4": ("Lab 4 - Secure MCP", run_mcp_lab),
        "5": ("Lab 5 - Rug pull", run_rug_pull_lab),
        "t": ("Run available lab checks", run_checks),
    }

    print("AI Security Labs - local launcher")
    exit_status = 0
    try:
        while True:
            for key, (title, _) in actions.items():
                print(f"{key}. {title}")
            print("q. Quit")
            selection = input("Select a lab: ").strip().lower()
            if selection == "q":
                return exit_status
            action = actions.get(selection)
            if action is None:
                print("Choose a lab number, t to run checks, or q to quit.")
                continue
            if action[1]() != 0:
                exit_status = 1
    except (EOFError, KeyboardInterrupt):
        print("\nExiting the lab launcher.")
        return exit_status


if __name__ == "__main__":
    raise SystemExit(main())
