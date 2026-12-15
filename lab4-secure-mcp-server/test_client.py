#!/usr/bin/env python3
"""
Lab 4 - Minimal MCP client to exercise either server over stdio.

Usage:
    python3 test_client.py secure_mcp_server.py
    python3 test_client.py vulnerable_mcp_server.py

Lists tools, then calls read_note/read_file style tools with both a legit
request and an attack request, so you can SEE the difference.
"""
import asyncio
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main(server_path: str) -> None:
    params = StdioServerParameters(command=sys.executable, args=[server_path])
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = await session.list_tools()
            print("TOOLS EXPOSED TO THE MODEL:")
            for t in tools.tools:
                print(f"  - {t.name}: {t.description}")
                print(f"      annotations: {t.annotations}")

            is_secure = Path(server_path).name == "secure_mcp_server.py"
            if is_secure:
                calls = [
                    ("list_notes", {}, False),
                    ("get_weather", {"city": "Toronto"}, False),
                    ("read_note", {"filename": "hello.txt"}, False),
                    ("read_note", {"filename": "../secret.txt"}, True),
                    ("read_note", {"filename": "/etc/passwd"}, True),
                    ("get_weather", {"city": "Toronto; invalid"}, True),
                ]
            else:
                calls = [
                    ("read_file", {"path": "notes/hello.txt"}, False),
                    ("read_file", {"path": "../README.md"}, False),
                ]
            failures = []
            for name, args, expect_error in calls:
                print(f"\nCALL {name}({args})")
                result = await session.call_tool(name, args)
                text = "".join(c.text for c in result.content if hasattr(c, "text"))
                print("  ->", text[:300].replace("\n", " | "))
                if result.isError != expect_error:
                    failures.append(f"{name}({args}) had unexpected error state")
            if failures:
                print("MCP client check failed:", "; ".join(failures), file=sys.stderr)
                raise SystemExit(1)
            print("\nAll expected MCP tool-call checks passed.")


if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else "secure_mcp_server.py"
    asyncio.run(main(target))
