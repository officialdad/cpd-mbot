# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Purpose

A Claude Code plugin that files MBOT CPD (Continuing Professional Development) activities through Claude in Chrome. This repository is public.

## Layout

- `skills/file-cpd-mbot/`: the procedure and its scripts. Read `SKILL.md` before any CPD work.
- `tests/`: tests for the scripts.
- `.claude-plugin/`: plugin and marketplace manifests.
- `activities/`, `docs/`: the user's private data. git ignores both.

## Commands

- Test: `python -I -m unittest discover -s tests` (needs Pillow).
- Check the plugin: `claude plugin validate .`

## Constraints

- Public repository: never commit personal data, proof documents, client names, or real portal ids.
- Submission: a run writes to a real professional record. Submit only after the user approves. MBOT allows no change after submission.
- Portal facts: read field names, categories, and limits from the live portal or MBOT documents. Never fill them from memory.
- Releases: release-please reads Conventional Commits. Never edit `CHANGELOG.md` or the version numbers by hand.
