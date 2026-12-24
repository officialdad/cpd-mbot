---
name: file-cpd-mbot
description: For MBOT (Malaysia Board of Technologists) Professional Technologists and Certified Technicians. Find proof of CPD activities of any category, enter them in the CPD portal as drafts, check them, report category totals, and submit them after approval. Use when the user asks to find, record, draft, check, summarise or submit CPD hours.
---

# MBOT CPD

For any MBOT Professional Technologist (Ts.) or Certified Technician (Tc.). Do not assume a job or a role.

`$SKILL` below means the directory that holds this file. Use its absolute path.
The user's data stays in the current working directory:

```
cpd.json                          cycle year dates
activities/<start-date>-<slug>/   activity.json, proof files, original/
activities/README.md              ledger, generated
```

Read [references/portal.md](references/portal.md) before you touch the portal.
Read [references/evidence.md](references/evidence.md) before you search for or redact proof.

## Rules

- Search nothing before the owner says yes.
- Drafts only. SUBMIT is permanent. Submit only after the owner approves the exact list.
- The owner logs in. Never enter a password.
- Proof holds personal data. Keep `activities/` out of any public repository.
- Claim only what a proof or the owner confirms. Record which.
- Portal values come from the live form. Run `probe` when a value is unknown.

## 1. Set up

Create `cpd.json` from the cycle year dates on the portal dashboard:

```json
{"cycle_start": "2030-01-01", "cycle_end": "2030-12-31", "registration": "Ts"}
```

`registration` is `Ts` or `Tc`. It changes the education cap.

Open the portal list at `/member/cpd` and note what it already holds.

## 2. Find proof

1. Ask the owner about their work and what they did this cycle year. Walk through the activity types:
   courses and study, conferences and seminars, fellowships and study tours, committee or project work,
   technical meetings, presenting, publications, MBOT assessor work, standards or panel appointments,
   online learning, mentoring, judging, consultation or lecturing, projects and R&D, voluntary work, soft skills.
2. Name the sources you can reach: email, Drive, calendar, local folders, other connectors.
3. Ask the owner which of them you can search. Wait for a yes.
4. Show the keywords from [references/evidence.md](references/evidence.md) for their activity types.
5. Ask for their own employers, organisers, professional bodies, providers and events. Add them.
6. Search only the approved sources, inside the cycle year.
7. List what you found. Ask which activities took place and what part the owner had.

## 3. Write one manifest per activity

`activities/<start-date>-<slug>/activity.json`:

```json
{
  "name": "Example Technology Seminar",
  "short_name": "Example seminars",
  "organiser": "Example Organiser",
  "start_date": "2030-03-04",
  "end_date": "2030-03-04",
  "days": 1,
  "hours": 6,
  "category": "A2",
  "description": "Attended a full-day seminar. Proof is the attendance certificate.",
  "support_docs": ["attendance"],
  "files": ["certificate.pdf"],
  "portal": {"id": null, "status": "not_entered"}
}
```

- `support_docs`: `attendance`, `program_book`, `course_structure`, `publication`,
  `assessor_schedule`, `certificate`, `appointment_letter`.
- `short_name`: optional label in the report. Equal labels merge, for example `2 Example seminars`.
- `format_id` (category form value), `field_id` (default `23`, ICT): optional.
- Category codes, caps and hours rules: [references/categories.json](references/categories.json).

```bash
python3 -I $SKILL/scripts/cpd.py validate
python3 -I $SKILL/scripts/cpd.py ledger
```

Fix every `ERROR` before you open the form.

Then check the live portal for duplicates. Run `cpd.py js dupes` and send the output to `javascript_tool`.
`same_name` means the portal holds it already: do not add it. `same_date`: ask the owner.

## 4. Save a draft

One activity at a time, with Claude in Chrome:

1. Open `https://cpd.mbot.org.my/member/cpd/add`. For a saved draft, open `/member/cpd/edit/<id>`.
2. Run `python3 -I $SKILL/scripts/cpd.py js fill <folder>`. Send the output to `javascript_tool`.
3. When `missing` lists a field, use `find` and `form_input` on that field.
4. Call `find` for the file input. Call `file_upload` with that `ref` and the paths the script printed.
5. Run `cpd.py js save <folder>` and send the output to `javascript_tool`.
6. Wait for `Record saved`.

On an edit, pass `--upload <file>...` to both `fill` and `save` with only the changed files.
`--upload` with no names changes the text only.

## 5. Check the drafts

Run `cpd.py js verify` and send the output to `javascript_tool`.

- `new_ids`: record each with `cpd.py set <folder> --id <n> --status saved`. Run `verify` again.
- `problems`, `error`: fix them, then run `verify` again.
- `unmanaged`: portal entries without a manifest. Tell the owner.

## 6. Report

Run `python3 -I $SKILL/scripts/cpd.py report`. Show its table unchanged:

| Category | Drafts | Claimed | Expected to count |
| --- | --- | --- | --- |
| Formal or informal education (A1) | Example course | 32 | 30 |
| Conference and seminar (A2) | 2 Example seminars, Example conference | 18 | 12 |
| Total | 4 activities | 50 | 42 |

Below the table, name every weak proof. A ticket proves registration, not attendance.

## 7. Submit

1. Run `cpd.py report --approval`. Show its output unchanged. It lists every saved entry.
2. Say that no change is possible afterwards. Ask the owner to approve. Wait for a clear yes.
3. Run `cpd.py js verify` for all activities. Keep the JSON it returns. It must show `"ok": true`.
4. Open `/member/cpd`.
5. Run `cpd.py js submit --ids <ids from step 1> --verify '<JSON from step 3>' --approved`.
   Send the output to `javascript_tool`.
6. Wait 8 seconds. The page reloads. Run the same snippet again until `submitting` is `null`.
7. Run `cpd.py js verify`. Record only the ids in `now_submitted`: `cpd.py record-submitted --ids <ids>`.
8. An entry that still shows as saved was not submitted. Tell the owner.
9. Run `cpd.py ledger`.

The script cannot see the owner's answer. `--approved` records that you asked. Never pass it without a yes.

## When a tool call stops

An aborted or refused browser call can still have run. Run `js verify` before you repeat any step.
