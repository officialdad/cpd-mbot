# Contributing

The most useful thing you can add is a category form value. The portal needs a number for each category, and only A1, A2, A6, B2 and B3 are recorded. A3, A4, A5, A7, A8, B1, D1, D2 and D3 are missing.

## Add a category form value

1. Log in to the MBOT CPD portal in Chrome.
2. Ask Claude to run `python3 -I skills/file-cpd-mbot/scripts/cpd.py js probe` and send the output to the page. It reads the form options and counts your entries. It changes nothing.
3. Put the number in `format_id` for that category in `skills/file-cpd-mbot/references/categories.json`.
4. State in the pull request that you read it from the live form, and the date.

## Other contributions

- **Portal changes:** a renamed field or a new page. Update `references/portal.md` and the script in `scripts/browser/`.
- **Guideline changes:** name the MBOT guideline version and date.
- **Search keywords:** add them to `references/evidence.md`.
- **Errors:** open an issue with the command, the error message and the step. Remove personal data first.

## Rules

- **No personal data.** Never add proof documents, names, client names, fees, identity numbers or real portal ids. This includes screenshots and test files.
- **Made-up test data.** Use names that start with `Example` and dates in 2030.
- **Portal facts.** Read them from the live portal or an MBOT document. Never write them from memory.
- **Submission safety.** A change must not let a script submit without the owner's approval.

## Set up

You need Python 3.9 or later, Node.js, poppler-utils and Pillow. Tests that miss a tool are skipped.

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install pillow
python -I -B -m unittest discover -s tests
claude plugin validate .
```

The browser tests use fake pages. If you change `scripts/browser/`, state whether you ran it on the live portal. Never submit an entry to test a change.

After a change to the report output or the flow, record the demo again. This needs [VHS](https://github.com/charmbracelet/vhs).

```bash
vhs demo/demo.tape
```

## Pull requests

- Branch from `main`. Keep one change per pull request.
- Write commit messages as [Conventional Commits](https://www.conventionalcommits.org/), for example `fix: read the renamed hours field`.
- Leave `CHANGELOG.md` and version numbers to release-please.
- **CI does not run on pull requests from forks.** Run the tests yourself and paste the result. A maintainer checks your change before merging.

Contributions use the [MIT licence](LICENSE).
