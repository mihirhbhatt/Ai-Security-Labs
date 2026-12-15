#!/usr/bin/env python3
"""
Lab 4 - SECURE MCP server (build this one).

Design rules applied (OWASP MCP Cheat Sheet / MCP security best practices):
  1. Least privilege tools: read-only, narrow purpose, honest annotations.
  2. Validate ALL inputs in code - tool args come from the LLM, i.e. from
     potentially-injected context. Never trust them.
  3. Sandbox file access: resolve path, require it stays inside LAB_NOTES_DIR,
     allowlist extensions, cap size. No shell, no arbitrary URLs (no SSRF).
  4. Fail closed with clear errors; log to STDERR (stdout is the MCP wire -
     printing there corrupts the protocol).
  5. Tool descriptions are short, accurate, and contain NO hidden instructions.
     (A description is an instruction to the model - keep it boring.)

Run (stdio transport, for local use):
    LAB_NOTES_DIR=./notes python3 secure_mcp_server.py
Test with MCP Inspector:
    npx @modelcontextprotocol/inspector python3 secure_mcp_server.py
"""
import os
import re
import sys
from pathlib import Path

from mcp.server.fastmcp import FastMCP
from mcp.types import ToolAnnotations

NOTES_DIR = Path(os.environ.get("LAB_NOTES_DIR", "./notes")).resolve()
ALLOWED_SUFFIXES = {".txt", ".md"}
MAX_FILE_BYTES = 64_000
CITY_RE = re.compile(r"^[A-Za-z][A-Za-z '\-]{0,49}$")

# Simulated weather data (no network call -> no SSRF surface at all)
WEATHER = {
    "toronto": "12°C, partly cloudy (simulated)",
    "mississauga": "11°C, light rain (simulated)",
    "ottawa": "9°C, clear (simulated)",
    "vancouver": "14°C, overcast (simulated)",
}

mcp = FastMCP("secure-lab-tools")


def log(msg: str) -> None:
    print(f"[secure-mcp] {msg}", file=sys.stderr, flush=True)


@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False,
                                     idempotentHint=True, openWorldHint=False))
def get_weather(city: str) -> str:
    """Get the current simulated weather for a city name."""
    # Validate: type/shape in code, not just in the schema.
    if not isinstance(city, str) or not CITY_RE.match(city.strip()):
        raise ValueError("city must be a plain place name (letters, spaces, hyphens)")
    key = city.strip().lower()
    if key not in WEATHER:
        raise ValueError(f"unknown city in lab dataset: {city!r}. Known: {sorted(WEATHER)}")
    log(f"get_weather({key})")
    return WEATHER[key]


@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False,
                                     idempotentHint=True, openWorldHint=False))
def list_notes() -> str:
    """List the note filenames available in the lab notes folder."""
    if not NOTES_DIR.is_dir():
        return "(notes folder does not exist yet)"
    names = sorted(p.name for p in NOTES_DIR.iterdir()
                   if p.is_file() and p.suffix.lower() in ALLOWED_SUFFIXES)
    log(f"list_notes -> {names}")
    return "\n".join(names) if names else "(no notes)"


@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False,
                                     idempotentHint=True, openWorldHint=False))
def read_note(filename: str) -> str:
    """Read a single .txt/.md note by filename from the lab notes folder."""
    # --- Sandbox enforcement (the heart of this lab) ---
    if not isinstance(filename, str) or not filename.strip():
        raise ValueError("filename is required")
    # Reject path separators outright: we accept a bare filename only.
    if "/" in filename or "\\" in filename or filename.strip() in {".", ".."}:
        raise ValueError("filename must be a bare filename, not a path")
    candidate = (NOTES_DIR / filename).resolve()
    if NOTES_DIR not in candidate.parents and candidate != NOTES_DIR:
        raise ValueError("access denied: outside notes folder")
    if candidate.suffix.lower() not in ALLOWED_SUFFIXES:
        raise ValueError("only .txt and .md notes can be read")
    if not candidate.is_file():
        raise ValueError(f"note not found: {filename!r}")
    if candidate.stat().st_size > MAX_FILE_BYTES:
        raise ValueError("note too large")
    log(f"read_note({filename})")
    return candidate.read_text(encoding="utf-8", errors="replace")


if __name__ == "__main__":
    NOTES_DIR.mkdir(parents=True, exist_ok=True)
    log(f"starting on stdio transport; notes dir = {NOTES_DIR}")
    mcp.run(transport="stdio")
