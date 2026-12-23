# Proof

## Keywords

Ask first. Search only the sources the owner approved, inside the cycle year.
Use the rows that match the owner's activities. Add their own employers, organisers,
professional bodies, providers and event names.

| Activity | Code | English | Malay |
| --- | --- | --- | --- |
| Courses, study | A1 | certificate, "certificate of attendance", training, workshop, transcript | sijil, kursus, latihan, bengkel, transkrip |
| Conference, seminar | A2 | conference, seminar, symposium, congress, ticket, registration, "thank you for joining" | persidangan, seminar, simposium, pendaftaran, "terima kasih kerana menyertai" |
| Fellowship, study tour | A3 | fellowship, attachment, "site visit", "study tour" | sangkutan, "lawatan tapak", "lawatan sambil belajar" |
| Committee, project member | A4 | committee, secretariat, organising, "appointment as member" | jawatankuasa, urus setia, penganjur, "lantikan ahli" |
| Technical meeting | A5 | "technical committee", "working group", minutes, "meeting invitation" | "jawatankuasa teknikal", "kumpulan kerja", minit mesyuarat |
| Presenting | A6 | speaker, presenter, "invitation to speak", poster | penceramah, pembentang, ceramah, pembentangan |
| Publication | A7 | "acceptance letter", DOI, proceedings, journal, chapter, "technical report" | penerbitan, jurnal, prosiding, "laporan teknikal" |
| MBOT assessor | A8 | assessor, accreditation, MBOT, "assessment schedule" | penilai, akreditasi |
| Standards, panels | B1 | NOSS, panel, evaluator, reviewer, JPK, MQA | panel, penilai, pemeriksa |
| Online learning | B2 | webinar, "course completion", "you have completed", e-learning | webinar, "tamat kursus", e-pembelajaran |
| Mentoring, lecturing | B3 | mentor, coach, judge, "part-time lecturer", consultant, "appointment letter" | mentor, hakim, juri, "pensyarah sambilan", perunding, "surat lantikan" |
| Projects, R&D | D1 | innovation, competition, award, research, prototype | inovasi, pertandingan, anugerah, penyelidikan |
| Voluntary work | D2 | volunteer, CSR, community programme | sukarelawan, "khidmat masyarakat" |
| Soft skills | D3 | leadership, ethics, ISO, "project management" | kepimpinan, etika, "pengurusan projek" |

Payment records can confirm a role: "purchase order", honorarium, "pesanan belian", saguhati.

| Source | Where to look |
| --- | --- |
| Email | the keywords above, sent and received |
| Drive and local folders | file names with cert, sijil, letter, surat, report, poster, ticket |
| Photos | event days found above |
| Calendar | training, seminar, meeting, talk, kursus, mesyuarat |
| Course sites | the owner's completed-course page |

An offer or an invitation does not prove that the activity took place. Ask the owner.

## Strength

| Proof | Shows |
| --- | --- |
| Certificate, published article, signed delivery note, payment received | it happened |
| Photo of the owner at the event, named badge | attendance |
| Appointment letter, poster, programme | the plan and the role |
| Ticket, registration email | registration only |

Pair a weak proof with a second one.

## Redact

Put the untouched file in `original/`. Ignore `original/` in git. Write the redacted copy beside `activity.json`.

```bash
python3 -I $SKILL/scripts/redact.py render original/letter.pdf /tmp/letter.png
python3 -I $SKILL/scripts/redact.py boxes original/letter.pdf letter.pdf --region 1:100,200,600,240
python3 -I $SKILL/scripts/redact.py faces original/group.jpg group.jpg --region 40,30,130,140
python3 -I $SKILL/scripts/redact.py keep original/screen.jpg screen.jpg --region 200,20,1000,560
python3 -I $SKILL/scripts/redact.py pages original/letter.pdf letter.pdf --pages 1
```

- Coordinates: pixels on the rendered page, at the same `--dpi` (default 150).
- `boxes`, `faces`, `keep`: a PDF output holds images only, so no hidden text stays.
- `pages`: writes images only. The source text layer and metadata do not survive.
- Blur strength scales with the region. Look at the result. Use `boxes` for text that must not be read.
- `faces`: ask the owner which person they are. Do not identify anyone by face.
- Check: render the result and look at it before upload.

Redact what the reviewer does not need: third-party names, ID numbers, account numbers, fees, other people's faces and names.
Check confidentiality terms in a letter before you upload it.
