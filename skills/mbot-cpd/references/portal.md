# MBOT CPD portal notes

Observed on `https://cpd.mbot.org.my` in 2026. The portal can change. Check against the live page.

## Pages

| Path | Holds |
| --- | --- |
| `/member/dashboard` | cycle year dates, hour totals |
| `/member/cpd` | current entries, with Edit, Delete, Submit, View |
| `/member/cpd/add` | new entry form |
| `/member/cpd/edit/<id>` | draft edit form |
| `/member/cpd/view/<id>` | entry details and attachment links |

Guideline and membership information: <https://www.mbot.org.my>.

## Form fields

| Field | Name | Note |
| --- | --- | --- |
| Not listed | `other` | tick it on the add page before the other fields |
| Programme | `programme_name` | the add page also has a disabled search box |
| Organiser | `organisation` | same as above |
| Dates | `start_date`, `end_date` | `DD/MM/YYYY` |
| Days, hours | `number_days`, `requested_hours` | |
| Category | `cpd_format_id` | values in `categories.json` |
| Field of technology | `fieldstudy_id[]` | select2, ICT is `23`, trigger `change` |
| Details | `desc` | |
| Supporting documents | `support_docs[]` | values 8 to 14 |
| Files | file input | pdf, jpg, jpeg, png, 10MB each |
| Attached files | `existing_file[]` | a ticked box keeps the file, an unticked box removes it |
| Buttons | `SAVE` value `0`, `SUBMIT` value `4` | they sit side by side |

## Browser behaviour

- File input: `ref` values belong to one page load. Call `find` on the current page, then `file_upload`.
- Uploads: `file_upload` accepts files inside the session's working directories.
- Long output: `javascript_tool` cuts strings at about 1,000 characters.
- Blocked output: `javascript_tool` hides results that look like query strings or cookies.
- List page: the table shows 10 rows. A `fetch` of the page returns all rows.
- View page: seven supporting-document boxes, in value order 8 to 14.
- Submit: the row button opens a dialog. The confirm button reads `Yes, submit it!`. The page then reloads.
- Submitted rows: they keep only View.
