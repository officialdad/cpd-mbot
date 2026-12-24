# cpd-mbot

A Claude Code plugin that helps a registered MBOT technologist file CPD (Continuing Professional Development) hours. Claude collects your proof, enters each activity in the MBOT CPD portal through your own Chrome session, and submits after you approve.

> Unofficial. This project is not affiliated with or endorsed by the Malaysia Board of Technologists (MBOT).

> **Submission is permanent.** MBOT allows no change or delete after you submit an activity. Review every saved draft first.

> **Help wanted.** The plugin runs only with Claude Code and Claude in Chrome today. Contributions for Codex and other agents are welcome: see [issue #3](https://github.com/officialdad/cpd-mbot/issues/3).

## Demo

![Terminal replay of a run: Claude asks before it searches, saves four drafts, shows the category totals, lists the exact entries, and submits after a yes.](assets/demo.gif)

This is a scripted replay, not a live recording. All activities, names and ids are made up. The two tables come from the real `cpd.py`.

## Requirements

- Claude Code.
- [Claude in Chrome](https://code.claude.com/docs/en/chrome). The skill drives the portal through this extension, so other agents cannot run it.
- An MBOT CPD portal account. You log in yourself. Claude never takes your password.
- Python 3.9 or later.
- Pillow and poppler-utils (`pdftoppm`), for the redaction scripts.
- Optional: Gmail, Google Drive, and Google Calendar connectors, to find proof.

## Install

Paste this prompt into Claude Code:

```text
Install the cpd-mbot Claude Code plugin and check its requirements.

1. Run: claude plugin marketplace add officialdad/cpd-mbot
2. Run: claude plugin install cpd-mbot@cpd-mbot
3. Run `claude plugin list` and check that cpd-mbot@cpd-mbot is enabled.
4. Check these requirements and report each one as OK or missing:
   - `python3` is Python 3.9 or later
   - Pillow: `python3 -I -c "import PIL"` succeeds (keep the `-I`)
   - pdftoppm, from poppler-utils
   - Claude in Chrome (https://code.claude.com/docs/en/chrome). If you cannot check it, tell me to run /chrome.
5. Ask me before you install anything that is missing. Run its check from step 4 again after the install.
6. Do not open the MBOT portal or ask for my password.
7. Finish by telling me to run /reload-plugins, and that I need an MBOT CPD portal account.

The Gmail, Google Drive, and Google Calendar connectors are optional.
```

Or type the commands yourself:

```text
/plugin marketplace add officialdad/cpd-mbot
/plugin install cpd-mbot@cpd-mbot
```

## A run

Start Claude Code in an empty private directory, log in to the portal in Chrome, then ask:

```text
/file-cpd-mbot
```

You can also ask in plain words, for example "file my MBOT CPD hours". The full name `/cpd-mbot:file-cpd-mbot` works too.

1. Claude reads the portal and your ledger, and checks for duplicates by name and date.
2. Claude finds activities in your cycle year and saves the proof under `activities/`.
3. You confirm which activities happened and what each file shows.
4. Claude enters each activity and clicks SAVE. A saved draft stays editable.
5. You review the drafts in the portal.
6. Claude shows every saved entry and clicks SUBMIT only after you approve.

The category totals after the drafts are saved:

![Table of claimed and expected hours per category. Formal or informal education claims 32 hours and counts 30. The total claims 51 and counts 49.](assets/report.png)

The approval request before submission:

![Table of four entries with portal id, start date, category and hours, then the warning that submission is permanent and the question whether to submit.](assets/approval.png)

Approval is a rule in the skill instructions. A script cannot see your answer.
The submit script also requires the exact saved ids and a clean portal check from the last 15 minutes.

MBOT decides which hours it accepts. Category and hour choices are the agent's reading of the guideline, so check them.

## Privacy

- Proof documents often hold your identity card number, fees, client names, and other people's faces.
- The plugin keeps them in `activities/` on your machine. Do not push that directory to a public repository.
- Claude reads your documents, and the files you approve are uploaded to MBOT.
- Black out what MBOT does not need before an upload. Check client confidentiality terms.
- This repository holds no user data.

## Development

```bash
pip install pillow
python -I -m unittest discover -s tests
```

Record the demo again with [VHS](https://github.com/charmbracelet/vhs) after you change the report output or the flow:

```bash
vhs demo/demo.tape
```

[CONTRIBUTING.md](CONTRIBUTING.md) covers what to add and how to send it.

Releases come from [Conventional Commits](https://www.conventionalcommits.org/) through release-please.

## License

[MIT](LICENSE)
