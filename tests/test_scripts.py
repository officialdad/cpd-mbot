import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent / "skills" / "file-cpd-mbot" / "scripts"
NODE = shutil.which("node")
POPPLER = all(shutil.which(t) for t in ("pdftoppm", "pdfinfo"))
try:
    from PIL import Image, ImageDraw
except ImportError:
    Image = None


def run(script, *args):
    return subprocess.run([sys.executable, "-I", str(SCRIPTS / script), *map(str, args)],
                          capture_output=True, text=True)


def manifest(**changes):
    data = {
        "name": "Example Workshop", "organiser": "Example Organiser",
        "start_date": "2030-03-04", "end_date": "2030-03-05", "days": 2, "hours": 5,
        "category": "B3", "description": "Example description.",
        "support_docs": ["appointment_letter"], "files": ["letter.pdf"],
    }
    data.update(changes)
    return data


class Workspace(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        (self.root / "cpd.json").write_text('{"cycle_start": "2030-01-01", "cycle_end": "2030-12-31"}')

    def add(self, slug, **changes):
        folder = self.root / "activities" / slug
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "letter.pdf").write_bytes(b"%PDF-1.4 example")
        (folder / "activity.json").write_text(json.dumps(manifest(**changes)))
        return folder

    def cpd(self, *args):
        return run("cpd.py", "--root", self.root, *args)


class ValidateTest(Workspace):
    def test_valid_manifest(self):
        self.add("a")
        result = self.cpd("validate")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_rejects_bad_input(self):
        cases = {
            "outside the cycle": {"start_date": "2029-12-01", "end_date": "2029-12-01"},
            "before start_date": {"end_date": "2030-03-01"},
            "file not found": {"files": ["absent.pdf"]},
            "unredacted source": {"files": ["original/letter.pdf"]},
            "unknown support_docs": {"support_docs": ["nothing"]},
            "no form value": {"category": "A5", "hours": 2},
            "unknown category": {"category": "Z9"},
            "missing fields": {"name": ""},
        }
        for message, changes in cases.items():
            with self.subTest(message):
                self.add("case", **changes)
                result = self.cpd("validate")
                self.assertEqual(result.returncode, 1)
                self.assertIn(message, result.stdout)

    def test_flags_duplicates(self):
        self.add("a")
        self.add("b")
        result = self.cpd("validate")
        self.assertEqual(result.returncode, 1)
        self.assertIn("repeats", result.stdout)


class ReportTest(Workspace):
    def test_report_table_shape_merge_and_caps(self):
        self.add("a", name="Course one", category="A1", hours=32)
        self.add("b", name="Class one", short_name="Example classes", start_date="2030-04-01", end_date="2030-04-01")
        self.add("c", name="Class two", short_name="Example classes", start_date="2030-05-01", end_date="2030-05-01")
        self.add("d", name="Example talk", start_date="2030-06-01", end_date="2030-06-01")
        result = self.cpd("report")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines(), [
            "| Category | Drafts | Claimed | Expected to count |",
            "| --- | --- | --- | --- |",
            "| Formal or informal education (A1) | Course one | 32 | 30 |",
            "| Mentoring and lecturing (B3) | 2 Example classes, Example talk | 15 | 10 |",
            "| Total | 4 activities | 47 | 40 |",
        ])

    def test_technician_has_lower_education_cap(self):
        (self.root / "cpd.json").write_text(
            '{"cycle_start": "2030-01-01", "cycle_end": "2030-12-31", "registration": "Tc"}')
        self.add("a", category="A1", hours=32)
        self.assertIn("| 32 | 20 |", self.cpd("report").stdout)

    def test_ledger_holds_report(self):
        self.add("a")
        self.assertEqual(self.cpd("ledger").returncode, 0)
        ledger = (self.root / "activities" / "README.md").read_text()
        self.assertIn("| Mentoring and lecturing (B3) | Example Workshop | 5 | 5 |", ledger)

    def test_keeps_hand_written_ledger(self):
        self.add("a")
        target = self.root / "activities" / "README.md"
        target.write_text("mine")
        self.assertEqual(self.cpd("ledger").returncode, 2)
        self.assertEqual(target.read_text(), "mine")


class JsTest(Workspace):
    def token(self):
        source = self.cpd("js", "verify").stdout.splitlines()[0]
        return json.loads(source.removeprefix("const P = ").removesuffix(";"))["token"]

    def verified(self, **changes):
        result = {"ok": True, "token": self.token(), "at": time.time() * 1000, **changes}
        return json.dumps(result)

    def submit(self, ids, verify):
        return self.cpd("js", "submit", "--ids", ids, "--verify", verify, "--approved")

    def two_saved(self):
        self.add("a", portal={"id": 7, "status": "saved"})
        self.add("b", name="Second", portal={"id": 8, "status": "saved"})

    def test_submit_needs_approval_exact_set_and_fresh_verify(self):
        self.two_saved()
        good = self.verified()
        self.assertEqual(self.cpd("js", "submit", "--ids", "7,8", "--verify", good).returncode, 2)
        for ids, verify in [("7", good), ("7,8,9", good), ("7,8", ""), ("7,8", self.verified(ok=False)),
                            ("7,8", self.verified(token="stale")),
                            ("7,8", self.verified(at=(time.time() - 3600) * 1000))]:
            with self.subTest(ids=ids, verify=verify):
                self.assertEqual(self.submit(ids, verify).returncode, 2)
        result = self.submit("8,7", good)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('{"ids": [8, 7]}', result.stdout)

    def test_changed_file_voids_verify(self):
        self.two_saved()
        good = self.verified()
        (self.root / "activities" / "a" / "letter.pdf").write_bytes(b"%PDF-1.4 changed")
        self.assertEqual(self.submit("7,8", good).returncode, 2)

    def test_approval_table_lists_saved_only(self):
        self.two_saved()
        self.add("c", name="Not entered")
        self.add("d", name="Done", portal={"id": 9, "status": "submitted"})
        out = self.cpd("report", "--approval").stdout
        self.assertIn("| 7 | Example Workshop |", out)
        self.assertIn("2 entries, ids 7,8", out)
        self.assertNotIn("Not entered", out)
        self.assertNotIn("Done", out)

    def test_record_submitted(self):
        self.two_saved()
        self.assertEqual(self.cpd("record-submitted", "--ids", "99").returncode, 2)
        self.assertEqual(self.cpd("record-submitted", "--ids", "7").returncode, 0)
        self.assertIn("1 entries, ids 8", self.cpd("report", "--approval").stdout)

    def test_submitted_activity_cannot_be_filled(self):
        self.add("a", portal={"id": 7, "status": "submitted"})
        self.assertEqual(self.cpd("js", "fill", "a").returncode, 2)

    def test_fill_payload_uses_portal_formats(self):
        self.add("a")
        result = self.cpd("js", "fill", "a")
        self.assertIn('"start": "04/03/2030"', result.stdout)
        self.assertIn('"format": "8"', result.stdout)
        self.assertIn("file_upload paths", result.stderr)

    @unittest.skipUnless(NODE, "node not installed")
    def test_snippets_parse(self):
        self.add("a", portal={"id": 7, "status": "saved"})
        commands = [("probe",), ("fill", "a"), ("save", "a"), ("verify",),
                    ("dupes",), ("submit", "--ids", "7", "--verify", self.verified(), "--approved")]
        for command in commands:
            with self.subTest(command[0]):
                source = self.root / f"{command[0]}.mjs"
                source.write_text(self.cpd("js", *command).stdout)
                check = subprocess.run([NODE, "--check", str(source)], capture_output=True, text=True)
                self.assertEqual(check.returncode, 0, check.stderr)

    def node(self, stub, snippet_text, tail=""):
        source = self.root / "run.mjs"
        body = snippet_text.replace("await (async () => {", "const out = await (async () => {", 1)
        source.write_text(stub + body + "\nawait new Promise((r) => setTimeout(r, 300));\n" + tail)
        result = subprocess.run([NODE, str(source)], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout.strip()

    def submit_stub(self, first_page, after_paging):
        return f"""
const clicked = [];
const make = (textContent, value) => ({{ textContent, value, click: () => clicked.push(textContent + value) }});
let rows = {json.dumps(first_page)}.map((v) => make('Submit', v));
const length = {{ options: [{{ value: '10' }}, {{ value: '100' }}], value: '10',
  dispatchEvent: () => {{ rows = {json.dumps(after_paging)}.map((v) => make('Submit', v)); }} }};
const confirm = make('Yes, submit it!', '');
globalThis.location = {{ pathname: '/member/cpd' }};
globalThis.document = {{ querySelector: () => length,
  querySelectorAll: (s) => (s === 'button' ? [confirm] : rows) }};
"""

    @unittest.skipUnless(NODE, "node not installed")
    def test_submit_clicks_only_allowlisted_entry(self):
        self.add("a", portal={"id": 7, "status": "saved"})
        code = self.submit("7", self.verified()).stdout
        tail = "console.log(clicked.join(','));"
        self.assertEqual(self.node(self.submit_stub(["6", "7"], []), code, tail), "Submit7,Yes, submit it!")
        self.assertEqual(self.node(self.submit_stub(["6"], ["6", "7"]), code, tail), "Submit7,Yes, submit it!")
        stop = self.node(self.submit_stub(["6"], ["6"]), code, "console.log(clicked.length, out);")
        self.assertTrue(stop.startswith("0 "))
        self.assertIn("stop", stop)

    def portal_stub(self, rows, views, path="/member/cpd", redirect=None):
        return f"""
const ROWS = {json.dumps(rows)}, VIEWS = {json.dumps(views)};
globalThis.location = {{ pathname: {json.dumps(path)} }};
globalThis.fetch = async (p) => ({{ ok: true, url: 'https://x' + ({json.dumps(redirect)} || p), text: async () => p,
  arrayBuffer: async () => new TextEncoder().encode('%PDF-1.4 example').buffer }});
const link = (id) => ({{ getAttribute: () => '/member/cpd/view/' + id }});
globalThis.DOMParser = class {{ parseFromString(p) {{
  if (p === '/member/cpd') return {{ querySelectorAll: () => ROWS.map((r) => ({{
    textContent: r.text, cells: [{{ textContent: r.status }}], querySelector: () => link(r.id) }})) }};
  const v = VIEWS[p.split('/').pop()];
  return {{ body: {{ textContent: v.text }}, querySelectorAll: (s) => (s === 'a'
    ? [{{ textContent: 'letter.pdf', getAttribute: () => '/f' }}]
    : [0, 1, 2, 3, 4, 5, 6].map((i) => ({{ checked: v.docs.includes(i + 8) }}))) }};
}} }};
"""

    def view(self, **changes):
        v = {"organiser": "Example Organiser", "days": 2, "field": "Information and Communication Technology (IT)",
             "docs": [14], **changes}
        text = (f"Name of Programme/Training Example Workshop Name Of Organiser {v['organiser']} "
                f"Start Date 04/03/2030 End Date 05/03/2030 Number of Days {v['days']} "
                f"Total CPD Hours Requested 5.0 MBOT Related Field Of Technology {v['field']} "
                "Type of CPD Activity B3 - x Details of Programme/Training Example description. "
                "Supporting Documentation")
        return {"text": text, "docs": v["docs"]}

    def verify(self, rows, views, **stub):
        code = self.cpd("js", "verify").stdout
        return json.loads(self.node(self.portal_stub(rows, views, **stub), code, "console.log(out);"))

    @unittest.skipUnless(NODE, "node not installed")
    def test_verify_results(self):
        self.add("a", portal={"id": 7, "status": "saved"})
        row = {"id": 7, "status": "Saved", "text": ""}
        clean = self.verify([row], {"7": self.view()})
        self.assertTrue(clean["ok"], clean)
        self.assertEqual(clean["token"], self.token())
        for field, value in {"organiser": "Other", "days": 1, "field": "Other field", "docs": [8]}.items():
            with self.subTest(field):
                result = self.verify([row], {"7": self.view(**{field: value})})
                self.assertFalse(result["ok"])
                self.assertIsNone(result["token"])
        self.assertIn("error", self.verify([], {}))
        self.assertIn("error", self.verify([row], {"7": self.view()}, redirect="/login"))
        done = self.verify([{**row, "status": "Submitted"}], {"7": self.view()})
        self.assertEqual(done["now_submitted"], [7])

    @unittest.skipUnless(NODE, "node not installed")
    def test_verify_reports_manifest_missing_from_portal(self):
        self.add("a")
        other = {"id": 3, "status": "Saved", "text": ""}
        view = self.view()
        view["text"] = view["text"].replace("Example Workshop", "Something else")
        result = self.verify([other], {"3": view})
        self.assertFalse(result["ok"])
        self.assertIn("a: not in portal", result["problems"])

    @unittest.skipUnless(NODE, "node not installed")
    def test_fill_and_save_refuse_the_wrong_page(self):
        self.add("a", portal={"id": 7, "status": "saved"})
        self.add("b", name="New one")
        for folder, path in (("a", "/member/cpd/add"), ("a", "/member/cpd/edit/8"), ("b", "/member/cpd/edit/7")):
            for action in ("fill", "save"):
                with self.subTest(folder=folder, action=action, path=path):
                    stub = f"globalThis.location = {{ pathname: '{path}' }};\n"
                    out = self.node(stub, self.cpd("js", action, folder).stdout, "console.log(out);")
                    self.assertIn("ERROR", out)


class PathTest(Workspace):
    def listed(self, name):
        folder = self.root / "activities" / "a"
        (folder / "activity.json").write_text(json.dumps(manifest(files=[name])))
        return self.cpd("validate")

    def test_rejects_files_outside_or_unredacted(self):
        folder = self.add("a")
        (folder / "Original").mkdir()
        (folder / "Original" / "raw.pdf").write_bytes(b"%PDF raw")
        (self.root / "outside.pdf").write_bytes(b"%PDF")
        (folder / "link.pdf").symlink_to(folder / "Original" / "raw.pdf")
        (folder / "away.pdf").symlink_to(self.root / "outside.pdf")
        for name in ("Original/raw.pdf", "link.pdf", "away.pdf", "../../outside.pdf",
                     str(self.root / "outside.pdf")):
            with self.subTest(name):
                self.assertEqual(self.listed(name).returncode, 1)


@unittest.skipUnless(Image, "Pillow not installed")
class RedactTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)
        self.source = self.dir / "source.png"
        image = Image.new("RGB", (100, 100), "white")
        ImageDraw.Draw(image).rectangle((40, 40, 59, 59), fill="red")
        image.save(self.source)

    def pixel(self, path, point):
        return Image.open(path).convert("RGB").getpixel(point)

    def redact(self, command, region, target="out.png"):
        result = run("redact.py", command, self.source, self.dir / target, "--region", region)
        return result, self.dir / target

    def test_boxes(self):
        result, out = self.redact("boxes", "40,40,60,60")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.pixel(out, (50, 50)), (0, 0, 0))
        self.assertEqual(self.pixel(out, (5, 5)), (255, 255, 255))

    def test_faces_blur_inside_only(self):
        _, out = self.redact("faces", "30,30,70,70")
        self.assertNotEqual(self.pixel(out, (50, 50)), (255, 0, 0))
        self.assertEqual(self.pixel(out, (5, 5)), (255, 255, 255))

    def test_keep_leaves_region_sharp(self):
        _, out = self.redact("keep", "45,45,55,55")
        self.assertEqual(self.pixel(out, (50, 50)), (255, 0, 0))
        self.assertNotEqual(self.pixel(out, (41, 41)), (255, 0, 0))

    def test_rejects_region_outside_page(self):
        result, out = self.redact("boxes", "50,50,500,500")
        self.assertEqual(result.returncode, 2)
        self.assertFalse(out.exists())

    def test_exif_rotation_is_applied(self):
        photo = self.dir / "photo.jpg"
        exif = Image.Exif()
        exif[0x0112] = 6
        Image.new("RGB", (80, 40), "white").save(photo, exif=exif)
        result = run("redact.py", "boxes", photo, self.dir / "out.jpg", "--region", "0,60,10,70")
        self.assertEqual(result.returncode, 0, result.stderr)
        with Image.open(self.dir / "out.jpg") as out:
            self.assertEqual(out.size, (40, 80))

    def test_blur_scales_with_region(self):
        big = self.dir / "big.png"
        image = Image.new("RGB", (800, 800), "white")
        ImageDraw.Draw(image).rectangle((300, 300, 499, 499), fill="black")
        image.save(big)
        run("redact.py", "faces", big, self.dir / "out.png", "--region", "200,200,600,600")
        self.assertGreater(self.pixel(self.dir / "out.png", (400, 400))[0], 60)

    def test_never_overwrites_source(self):
        result, _ = self.redact("boxes", "1,1,5,5", target="source.png")
        self.assertEqual(result.returncode, 2)
        self.assertEqual(self.pixel(self.source, (50, 50)), (255, 0, 0))

    @unittest.skipUnless(POPPLER, "poppler-utils not installed")
    def test_pdf_pages_drop_text(self):
        source = self.dir / "two.pdf"
        pages = [Image.new("RGB", (50, 50), "white") for _ in range(2)]
        pages[0].save(source, save_all=True, append_images=pages[1:], author="Secret Author")
        target = self.dir / "one.pdf"
        for command in (("pages", source, target, "--pages", "2"),
                        ("boxes", source, self.dir / "boxed.pdf", "--region", "2:1,1,9,9")):
            result = run("redact.py", *command)
            self.assertEqual(result.returncode, 0, result.stderr)
        info = subprocess.run(["pdfinfo", str(target)], capture_output=True, text=True).stdout
        self.assertRegex(info, r"Pages:\s+1\b")
        self.assertNotIn("Secret Author", info)
        self.assertEqual(run("redact.py", "pages", source, target, "--pages", "3").returncode, 2)


class ReadmeDemoTest(unittest.TestCase):
    def test_replay_runs_against_the_current_script(self):
        replay = Path(__file__).resolve().parent.parent / "demo" / "replay.py"
        result = subprocess.run([sys.executable, "-I", "-B", str(replay)], capture_output=True,
                                text=True, env={**os.environ, "DEMO_SPEED": "0"})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Submit is permanent. 4 entries", result.stdout)


if __name__ == "__main__":
    unittest.main()
