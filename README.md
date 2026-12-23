# cpd-mbot

A Claude Code plugin that helps a registered MBOT technologist file CPD (Continuing Professional Development) hours. Claude collects your proof, enters each activity in the MBOT CPD portal through your own Chrome session, and submits after you approve.

> Unofficial. This project is not affiliated with or endorsed by the Malaysia Board of Technologists (MBOT).

> **Submission is permanent.** MBOT allows no change or delete after you submit an activity. Review every saved draft first.

## Requirements

- Claude Code.
- [Claude in Chrome](https://code.claude.com/docs/en/chrome). The skill drives the portal through this extension, so other agents cannot run it.
- An MBOT CPD portal account. You log in yourself. Claude never takes your password.
- Python 3.9 or later.
- Pillow and poppler-utils (`pdftoppm`), for the redaction scripts.
- Optional: Gmail, Google Drive, and Google Calendar connectors, to find proof.

## Install

```text
/plugin marketplace add officialdad/cpd-mbot
/plugin install cpd-mbot@cpd-mbot
```

## A run

Start Claude Code in an empty private directory, log in to the portal in Chrome, then ask:

```text
/cpd-mbot:mbot-cpd
```

1. Claude reads the portal and your ledger, and checks for duplicates by name and date.
2. Claude finds activities in your cycle year and saves the proof under `activities/`.
3. You confirm which activities happened and what each file shows.
4. Claude enters each activity and clicks SAVE. A saved draft stays editable.
5. You review the drafts in the portal.
6. Claude shows every saved entry and clicks SUBMIT only after you approve.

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

Releases come from [Conventional Commits](https://www.conventionalcommits.org/) through release-please.

## License

[MIT](LICENSE)
