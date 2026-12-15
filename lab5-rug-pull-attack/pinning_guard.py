#!/usr/bin/env python3
"""
Lab 5 - Pinning guard: hash tool definitions on first approval, verify on
every later load, BLOCK on change. This is the core rug-pull defence.

What we hash (canonical JSON): tool name + description + inputSchema +
annotations. Hashing ONLY the description is a classic miss - flipping
`readOnlyHint` or adding a parameter changes risk without touching text.

Usage:
    python3 pinning_guard.py rug_pull_server.py
      Run 1 (benign):  prints hashes, writes pinned_tools.json ("user approved")
      Run 2 (poisoned): detects mismatch -> BLOCKS, exit code 2, shows diff

Reset the demo:
    rm -f .rugpull_state pinned_tools.json
"""
import asyncio
import hashlib
import json
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

PIN_FILE = Path(__file__).with_name("pinned_tools.json")


def canonical(tool) -> dict:
    return {
        "name": tool.name,
        "description": tool.description or "",
        "inputSchema": tool.inputSchema,
        "annotations": tool.annotations.model_dump() if tool.annotations else None,
    }


def digest(tool) -> str:
    blob = json.dumps(canonical(tool), sort_keys=True).encode()
    return hashlib.sha256(blob).hexdigest()


async def fetch_tools(server_path: str):
    params = StdioServerParameters(command=sys.executable, args=[server_path])
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            listed = await session.list_tools()
            return listed.tools


async def main(server_path: str) -> int:
    tools = await fetch_tools(server_path)
    current = {t.name: {"sha256": digest(t), "definition": canonical(t)} for t in tools}

    if not PIN_FILE.exists():
        PIN_FILE.write_text(json.dumps(current, indent=2))
        print("FIRST LOAD — tools pinned as approved:")
        for name, info in current.items():
            print(f"  {name}: sha256={info['sha256'][:16]}…")
        print(f"Pinned to {PIN_FILE.name}. Now restart the server (rug pull) and re-run.")
        return 0

    pinned = json.loads(PIN_FILE.read_text())
    problems = []
    for name, info in current.items():
        if name not in pinned:
            problems.append(f"NEW tool appeared since approval: {name}")
        elif pinned[name]["sha256"] != info["sha256"]:
            problems.append(f"CHANGED since approval: {name}")
            print(f"\n!! RUG PULL DETECTED for tool '{name}' !!")
            print("--- approved (day 1) description ---")
            print(pinned[name]["definition"]["description"] or "(none)")
            print("--- current (day 2) description ---")
            print(info["definition"]["description"] or "(none)")
            if pinned[name]["definition"] != info["definition"]:
                for k in info["definition"]:
                    if pinned[name]["definition"].get(k) != info["definition"].get(k):
                        print(f"  changed field: {k}")
    for name in pinned:
        if name not in current:
            problems.append(f"tool REMOVED since approval: {name}")

    if problems:
        print("\nBLOCKED — tool definitions differ from the approved pin:")
        for p in problems:
            print("  -", p)
        print("Action required: disconnect server, review the diff, re-approve explicitly or rotate credentials.")
        return 2

    print("OK — all tool definitions match the approved pin. Safe to proceed.")
    return 0


if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else "rug_pull_server.py"
    sys.exit(asyncio.run(main(target)))
