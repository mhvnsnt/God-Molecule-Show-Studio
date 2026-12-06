#!/usr/bin/env python3
"""List a GitHub repo directory via the MCP connector (read-only).
Usage: gh_list.py <owner> <repo> <path>
Prints one line per entry: <type> <size> <path>
"""
import json
import subprocess
import sys


def main():
    owner, repo, path = sys.argv[1], sys.argv[2], sys.argv[3]
    args = json.dumps({"owner": owner, "repo": repo, "path": path})
    out = subprocess.run(
        ["/opt/hatch/bin/github", "call-read-tool",
         "--name", "get_file_contents", "--arguments-json", args],
        capture_output=True, text=True, timeout=120,
    )
    d = json.loads(out.stdout)
    text = d["result"]["content"][0]["text"]
    try:
        entries = json.loads(text)
    except json.JSONDecodeError:
        print("RAW:", text[:2000])
        return
    if isinstance(entries, dict):
        print("FILE:", entries.get("name"), entries.get("size"))
        return
    for e in entries:
        print(f"{e['type']:4} {e['size']:>12}  {e['path']}")


if __name__ == "__main__":
    main()
