#!/usr/bin/env python3
"""Does research-before-buy give links to pages it opened, or links it only saw in search?

The script asks one purchase question (prompt.txt) twice, headless: once with the working copy of the plugin
and once with the copy at a git ref (default origin/main). Then it compares the links in each answer with the
pages that the run fetched. A link that the run never fetched came from a search snippet, so the answer must
mark it as a lead.

    python dev/research-before-buy/evals/links/run.py                  # working copy against origin/main
    python dev/research-before-buy/evals/links/run.py --ref <commit>   # against another version
    python dev/research-before-buy/evals/links/run.py --check run-old.jsonl run-new.jsonl

Each run costs about 0.5 USD and takes about two minutes. The installed plugin is switched off. Shell and file
tools are removed, and Claude in Chrome is off, so the runs cannot drive the user's browser; web search, page
fetch and subagents stay. A fetch that the site refused still counts as fetched here, so read the answer to see
whether it says so. The streams (run-*.jsonl) and the answers (answers-*.md) stay on this machine.
"""
import argparse
import io
import json
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import threading
from pathlib import Path
from urllib.parse import urlsplit

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
PLUGIN = Path("plugins") / "yili-skills"
SETTINGS = json.dumps({"enabledPlugins": {"yili-skills@yili-skills": False}})
URL = re.compile(r"https?://[^\s)\]>\"'<，。、）]+")


def claude_executable():
    """The CLI as a list of arguments. On Windows, npm installs a .cmd shim; call the binary behind it."""
    found = shutil.which("claude")
    if found and found.lower().endswith((".cmd", ".bat")):
        native = Path(found).parent / "node_modules" / "@anthropic-ai" / "claude-code" / "bin" / "claude.exe"
        return [str(native)] if native.exists() else ["cmd", "/c", found]
    return [found or "claude"]


def plugin_at(ref, into):
    """Write the plugin as it is at a git ref into a folder and return its path."""
    archive = subprocess.run(["git", "archive", ref, PLUGIN.as_posix()], cwd=REPO, capture_output=True, check=True)
    with tarfile.open(fileobj=io.BytesIO(archive.stdout)) as tar:
        tar.extractall(into, filter="data")
    return Path(into) / PLUGIN


def run(plugin_dir, stream):
    """Ask the question once with one copy of the plugin and save the stream."""
    empty = tempfile.mkdtemp()  # no CLAUDE.md or project files from this repository
    try:
        settings = Path(empty) / "settings.json"
        settings.write_text(SETTINGS, encoding="utf-8")
        command = [*claude_executable(), "-p", "--output-format", "stream-json", "--verbose",
                   "--no-session-persistence", "--no-chrome", "--max-budget-usd", "4.0",
                   "--plugin-dir", str(plugin_dir), "--settings", str(settings),
                   "--allowedTools", "WebSearch,WebFetch,Skill,ToolSearch,Agent",
                   "--disallowedTools", "Bash,PowerShell,Write,Edit,NotebookEdit,Workflow"]
        prompt = (HERE / "prompt.txt").read_text(encoding="utf-8")
        with open(stream, "w", encoding="utf-8") as sink:  # the prompt goes in on stdin, so no shell parses it
            subprocess.run(command, cwd=empty, input=prompt, stdout=sink, stderr=subprocess.DEVNULL,
                           text=True, encoding="utf-8", timeout=1500)
    finally:
        shutil.rmtree(empty, ignore_errors=True)


def same_page(url):
    parts = urlsplit(url.rstrip(".,;:*_`"))
    return (parts.netloc.lower().removeprefix("www.") + parts.path.rstrip("/")).lower()


def check(stream):
    """Print the skills loaded, the searches and fetches, and whether each link in the answer was fetched."""
    skills, searches, fetched, answer, result = [], 0, set(), "", {}
    for line in open(stream, encoding="utf-8"):
        try:
            entry = json.loads(line)
        except ValueError:
            continue
        if entry.get("type") == "assistant":
            for block in entry.get("message", {}).get("content", []):
                if block.get("type") != "tool_use":
                    continue
                args = block.get("input", {})
                if block.get("name") == "Skill":
                    skills.append(args.get("skill"))
                elif block.get("name") == "WebSearch":
                    searches += 1
                elif block.get("name") == "WebFetch" and args.get("url"):
                    fetched.add(same_page(args["url"]))
        elif entry.get("type") == "result":
            result, answer = entry, entry.get("result") or ""
    name = Path(stream).stem.removeprefix("run-")
    (Path(stream).parent / f"answers-{name}.md").write_text(answer, encoding="utf-8")
    links = list(dict.fromkeys(URL.findall(answer)))
    minutes = round(result.get("duration_ms", 0) / 60000, 1)
    print(f"=== {name}: {minutes} min, ${result.get('total_cost_usd', 0):.2f}, skills {skills}")
    print(f"searches {searches}, pages fetched {len(fetched)}, links in the answer {len(links)}")
    for link in links:
        print(f"  [{'fetched' if same_page(link) in fetched else 'search only'}] {link}")
    print()


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--ref", default="origin/main", help="git ref of the version to compare with")
    parser.add_argument("--check", nargs="+", metavar="STREAM", help="only check streams saved before")
    args = parser.parse_args()
    if args.check:
        for stream in args.check:
            check(stream)
        return
    with tempfile.TemporaryDirectory() as old_copy:
        copies = {"old": plugin_at(args.ref, old_copy), "new": REPO / PLUGIN}
        threads = [threading.Thread(target=run, args=(path, HERE / f"run-{name}.jsonl"))
                   for name, path in copies.items()]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
    for name in copies:
        check(HERE / f"run-{name}.jsonl")


if __name__ == "__main__":
    sys.exit(main())
