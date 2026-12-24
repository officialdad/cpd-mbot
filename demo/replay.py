"""Scripted replay of a skill run, recorded by demo.tape.

The conversation is written by hand. The two tables come from the real cpd.py on
made-up activities, so the demo cannot drift from what the script prints.
"""
import json
import os
import re
import subprocess
import sys
import tempfile
import textwrap
import time
from pathlib import Path

CPD = Path(__file__).resolve().parent.parent / "skills" / "file-cpd-mbot" / "scripts" / "cpd.py"
SPEED = float(os.environ.get("DEMO_SPEED", "1"))
WIDTH = 92

BOLD, DIM, RESET = "\033[1m", "\033[90m", "\033[0m"
GREEN, YELLOW, CYAN = "\033[32m", "\033[33m", "\033[36m"

# name, short label, category, hours, days, date, proof
ACTIVITIES = [
    ("Example Cloud Course", "Example course", "A1", 32, 4, "2030-02-10", "certificate"),
    ("Example Tech Conference", "Example conference", "A2", 12, 2, "2030-03-04", "certificate"),
    ("Example Online Module", "Example online module", "B2", 2, 1, "2030-05-18", "certificate"),
    ("Example Hackathon Judge", "Example judging", "B3", 5, 1, "2030-06-22", "appointment_letter"),
]


def pause(seconds):
    time.sleep(seconds * SPEED)


def out(text="", wait=0.12):
    print(text, flush=True)
    pause(wait)


def user(text):
    sys.stdout.write(f"\n{BOLD}{CYAN}> {RESET}")
    pause(0.6)
    for char in text:
        sys.stdout.write(char)
        sys.stdout.flush()
        pause(0.028)
    out("", 0.7)


def claude(*lines):
    out()
    for index, line in enumerate(lines):
        out(f"{GREEN}●{RESET} {line}" if index == 0 else f"  {line}", 0.3)
    pause(0.8)


def tool(call, result):
    out(f"\n{GREEN}●{RESET} {BOLD}{call}{RESET}", 0.5)
    out(f"  {DIM}└ {result}{RESET}", 0.6)


def table(markdown):
    """Draw a markdown table with box lines, wrapping the widest column."""
    rows = [[c.strip() for c in line.strip("|").split("|")] for line in markdown]
    del rows[1]
    widths = [max(len(row[i]) for row in rows) for i in range(len(rows[0]))]
    spare = WIDTH - 3 * len(widths) - 3
    while sum(widths) > spare:
        widths[widths.index(max(widths))] -= 1

    def rule(left, middle, right):
        out(f"  {left}{middle.join('─' * (w + 2) for w in widths)}{right}", 0.04)

    rule("┌", "┬", "┐")
    for number, row in enumerate(rows):
        cells = [textwrap.wrap(cell, width) or [""] for cell, width in zip(row, widths)]
        for line in range(max(map(len, cells))):
            parts = (f" {(c[line] if line < len(c) else ''):<{w}} " for c, w in zip(cells, widths))
            out(f"  │{'│'.join(parts)}│", 0.04)
        if number < len(rows) - 1:
            rule("├", "┼", "┤")
    rule("└", "┴", "┘")


def clear():
    # Wipe scrollback too: after a scroll, vhs Wait reads stale lines and times out.
    print("\033[2J\033[3J\033[H", end="", flush=True)


def markdown_output(text):
    lines = text.splitlines()
    while lines:
        if lines[0].startswith("|"):
            block = []
            while lines and lines[0].startswith("|"):
                block.append(lines.pop(0))
            table(block)
        else:
            line = lines.pop(0)
            out(f"  {YELLOW}{line}{RESET}" if re.match("Submit is permanent", line) else f"  {line}")


def sample_data(root):
    (root / "cpd.json").write_text(json.dumps(
        {"cycle_start": "2030-01-01", "cycle_end": "2030-12-31", "registration": "Ts"}))
    for number, (name, label, code, hours, days, date, proof) in enumerate(ACTIVITIES, 1001):
        folder = root / "activities" / f"{date}-{label.lower().replace(' ', '-')}"
        folder.mkdir(parents=True)
        (folder / "proof.pdf").write_bytes(b"%PDF-1.4 sample")
        (folder / "activity.json").write_text(json.dumps({
            "name": name, "short_name": label, "organiser": "Example Organiser",
            "start_date": date, "end_date": date, "days": days, "hours": hours,
            "category": code, "description": "Sample.", "support_docs": [proof],
            "files": ["proof.pdf"], "portal": {"id": number, "status": "saved"},
        }))


def cpd(root, *args):
    command = [sys.executable, "-I", "-B", str(CPD), "--root", str(root), *args]
    return subprocess.run(command, check=True, capture_output=True, text=True).stdout


def main():
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        sample_data(root)

        out(f"{DIM}Illustrative replay. All activities, names and ids are made up.{RESET}", 1)
        user("/file-cpd-mbot")
        claude("Before I search anything: what did you do in this cycle year?",
               "For example courses, conferences, online learning, judging or mentoring.")
        user("a cloud course, a conference, an online module, and I judged a hackathon")
        claude("I can search email, Drive, calendar and local folders. Which ones can I use?",
               "Keywords: certificate, sijil, conference, webinar, judge, \"appointment letter\"",
               "Add your employer, organisers or event names.")
        user("email and drive. add \"Example Organiser\"")
        tool("Search email and Drive (cycle year only)", "4 activities with proof")
        claude("Did all 4 take place, and do the files show your part in each?")
        user("yes, all 4")
        tool("Bash(cpd.py validate)", cpd(root, "validate").splitlines()[-1])
        tool("Chrome: save 4 drafts in the MBOT portal", "Record saved ×4. Drafts stay editable.")
        tool("Chrome: verify drafts against the manifests", "4 match, 0 problems")
        pause(2)

        clear()
        claude("Drafts saved. Review them in the portal.")
        out()
        markdown_output(cpd(root, "report"))
        out(f"\n  {DIM}A1 counts 30 of 32 hours because of the category cap.{RESET}")
        pause(5)
        user("looks right, submit them")

        clear()
        claude("This is the exact list I will submit:")
        out()
        markdown_output(cpd(root, "report", "--approval"))
        claude("MBOT allows no change after submission. Submit these 4 entries?")
        pause(5)
        user("yes, submit")
        clear()
        tool("Chrome: submit ids 1001,1002,1003,1004", "The portal shows Submitted ×4")
        claude("Done. 4 activities submitted and recorded in activities/README.md.")
        pause(4)


if __name__ == "__main__":
    main()
