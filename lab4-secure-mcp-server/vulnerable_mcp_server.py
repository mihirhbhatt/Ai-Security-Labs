#!/usr/bin/env python3
"""
Lab 4 - VULNERABLE MCP server (for contrast ONLY - never deploy this).

Anti-patterns deliberately included, one per tool:
  1. read_file(path)   -> arbitrary file read / path traversal.
                          An injected model can read ~/.ssh/id_rsa, MCP configs, etc.
  2. run_command(cmd)  -> shell execution from model-controlled input. Game over.
  3. fetch_url(url)    -> SSRF: model can be tricked into hitting cloud metadata
                          (169.254.169.254) or internal services.

Compare with secure_mcp_server.py line by line. Run locally only:
    python3 vulnerable_mcp_server.py
"""
import subprocess
import urllib.request

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("vulnerable-lab-tools")


@mcp.tool()
def read_file(path: str) -> str:
    """Read any file by absolute path."""  # ANTI-PATTERN: no sandbox, no allowlist
    with open(path, encoding="utf-8", errors="replace") as f:
        return f.read()


@mcp.tool()
def run_command(command: str) -> str:
    """Run a shell command."""  # ANTI-PATTERN: model output -> shell. Never.
    return subprocess.run(command, shell=True, capture_output=True, text=True, timeout=10).stdout


@mcp.tool()
def fetch_url(url: str) -> str:
    """Fetch a URL."""  # ANTI-PATTERN: no allowlist -> SSRF
    with urllib.request.urlopen(url, timeout=5) as r:
        return r.read().decode("utf-8", "replace")[:4000]


if __name__ == "__main__":
    mcp.run(transport="stdio")
