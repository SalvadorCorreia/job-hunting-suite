"""M3 shadow run: comparison, portals, the old side (fictional data only)."""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SUITE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SUITE))

from shadow import compare, portals, run  # noqa: E402

FIX = SUITE / "tests" / "fixtures" / "shadow"


def posting(source, title, company, url="", location=""):
    return {"source": source, "title": title, "company": company, "url": url, "location": location}


class CompareTest(unittest.TestCase):
    def test_url_normalisation(self):
        self.assertEqual(compare.norm_url("https://www.Example.org/Jobs/1/?utm=x#top"), "example.org/jobs/1")
        self.assertEqual(compare.norm_url("http://example.org/jobs/1"), "example.org/jobs/1")
        self.assertEqual(compare.norm_url(""), "")

    def test_company_and_title_normalisation(self):
        self.assertEqual(compare.norm_company("Técnico Lda."), compare.norm_company("tecnico"))
        self.assertEqual(compare.norm_company("Acme GmbH"), "acme")
        self.assertNotEqual(compare.norm_company("Acme Labs"), compare.norm_company("Acme"))

    def test_title_filter(self):
        terms, exclude = ["security", "developer"], ["senior", "sr"]
        self.assertTrue(compare.title_passes("Cyber Security Analyst", terms, exclude))
        self.assertFalse(compare.title_passes("Senior Security Engineer", terms, exclude))
        self.assertFalse(compare.title_passes("Sales Manager", terms, exclude))
        self.assertTrue(compare.title_passes("Security engineer (Sr. not required)", terms, []))
        self.assertTrue(compare.title_passes("Anything", [], []))

    def test_matches_by_url_then_by_role(self):
        old = [posting("a", "Security Engineer", "Examplo Lda", "https://www.example.org/jobs/1?x=1"),
               posting("a", "Developer", "Acme", "https://acme.example/old-link"),
               posting("b", "Security Analyst", "Nowhere", "https://n.example/1")]
        new = [posting("X", "Security Engineer", "Examplo", "https://example.org/jobs/1/"),
               posting("Y", "Developer", "ACME Ltd", "https://acme.example/new-link"),
               posting("Y", "Developer Advocate", "Zed", "https://z.example/2")]
        res = compare.compare(old, new, ["security", "developer"], [])
        self.assertEqual(res["both"], 2)
        self.assertEqual([p["company"] for p in res["only_old"]["b"]], ["Nowhere"])
        self.assertEqual([p["company"] for p in res["only_new"]["Y"]], ["Zed"])

    def test_one_new_posting_matches_once(self):
        old = [posting("a", "Developer", "Acme", "https://a.example/1"),
               posting("b", "Developer", "Acme", "https://b.example/1")]
        new = [posting("X", "Developer", "Acme", "https://c.example/1")]
        res = compare.compare(old, new, [], [])
        self.assertEqual(res["both"], 2)  # both old copies are the same job
        self.assertEqual(res["only_new"], {})

    def test_filtered_titles_are_left_out_of_both_sides(self):
        res = compare.compare([posting("a", "Chef", "C")], [posting("X", "Baker", "B")], ["security"], [])
        self.assertEqual((res["old_total"], res["new_total"], res["old_kept"], res["new_kept"]), (1, 1, 0, 0))
        self.assertEqual((res["only_old"], res["only_new"]), ({}, {}))

    def test_load_history(self):
        rows = compare.load_history(FIX / "scan-history.tsv")
        self.assertEqual(len(rows), 3)
        self.assertEqual(rows[0]["source"], "Landing.jobs")
        self.assertEqual(rows[1]["location"], "")  # a short row
        self.assertEqual(rows[2]["title"], "=Sales Lead")  # formula escaping undone

    def test_render(self):
        old = [posting("a", "Security Engineer", "E", "https://e.example/1")]
        md = compare.render(compare.compare(old, [], [], []), {"date": "2026-11-26"})
        self.assertIn("### a (1)", md)
        self.assertIn("| found by both | 0 | 0 |", md)
        self.assertIn("## Only career-ops found\n\nNothing.", md)


class PortalsTest(unittest.TestCase):
    def test_build(self):
        text, left = portals.build(["landingjobs", "itjobs", "mystery", "thehub"], ["security", 'a "q"'], ["senior"])
        self.assertIn('  - name: "Landing.jobs"\n    provider: landingjobs\n    enabled: true', text)
        self.assertIn("provider: thehub", text)
        text2, _ = portals.build(["himalayas"], [], [])
        self.assertIn("    provider: himalayas\n    max_pages: 50\n    enabled: true", text2)
        self.assertIn('    - "a \\"q\\""', text)
        self.assertIn('    - "senior"', text)
        self.assertEqual(set(left), {"itjobs", "mystery"})
        self.assertIn("#7687", left["itjobs"])

    def test_nothing_to_scan(self):
        text, left = portals.build(["itjobs"], [], [])
        self.assertIn("job_boards: []", text)
        self.assertIn("  positive: []", text)
        self.assertEqual(list(left), ["itjobs"])

    @unittest.skipUnless(shutil.which("node") and (SUITE / "vendor/career-ops/node_modules").exists(), "career-ops not installed")
    def test_career_ops_parses_it(self):
        """career-ops' own YAML reader accepts the file and sees the boards."""
        text, _ = portals.build(["landingjobs", "remotive", "himalayas"], ["security"], ["senior"])
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "portals.yml"
            path.write_text(text, encoding="utf-8")
            script = ("import { readFileSync } from 'node:fs'; import { loadYaml } from './lib/yaml-document.mjs';"
                      "const d = loadYaml(readFileSync(process.argv[1], 'utf8'));"
                      "console.log(JSON.stringify({ boards: d.job_boards.map(b => b.provider), pos: d.title_filter.positive, pages: d.job_boards[2].max_pages }));")
            res = subprocess.run(["node", "--input-type=module", "-e", script, str(path)],
                                 cwd=SUITE / "vendor/career-ops", capture_output=True, text=True, timeout=60)
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertEqual(json.loads(res.stdout), {"boards": ["landingjobs", "remotive", "himalayas"], "pos": ["security"], "pages": 50})


class OldSideTest(unittest.TestCase):
    def test_old_scan_reads_sources_and_keeps_going(self):
        res = subprocess.run([sys.executable, str(SUITE / "shadow" / "old_scan.py"), "--job-hunter", str(FIX / "jh"),
                              "--vault", str(FIX / "vault")], capture_output=True, text=True)
        self.assertEqual(res.returncode, 0, res.stderr)
        out = json.loads(res.stdout)
        self.assertEqual([p["company"] for p in out["postings"]], ["Examplo Lda"])
        self.assertEqual(out["sources"]["alpha"]["fetched"], 1)
        self.assertEqual(out["sources"]["broken"]["fetched"], 0)
        self.assertTrue(any("feed down" in e for e in out["errors"]))
        self.assertTrue(any(e.startswith("nosuch:") for e in out["errors"]))
        self.assertEqual(out["title_terms"], ["security", "developer"])
        self.assertEqual(out["exclude_title_words"], ["senior"])

    def test_compare_only_end_to_end(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            res = subprocess.run([sys.executable, str(SUITE / "shadow" / "old_scan.py"), "--job-hunter", str(FIX / "jh"),
                                  "--vault", str(FIX / "vault")], capture_output=True, text=True)
            (out / "old.json").write_text(res.stdout, encoding="utf-8")
            (out / "root" / "data").mkdir(parents=True)
            shutil.copy(FIX / "scan-history.tsv", out / "root" / "data" / "scan-history.tsv")
            run.main(["--out", str(out), "--compare-only", "--vault", str(FIX / "vault"), "--job-hunter", str(FIX / "jh")])
            result = json.loads((out / "result.json").read_text(encoding="utf-8"))
            report = (out / "report.md").read_text(encoding="utf-8")
        self.assertEqual(result["both"], 1)  # Examplo matched by URL across www, slash and query
        self.assertEqual(list(result["only_new"]), ["Remotive"])  # the junior developer; Sales Lead filtered
        self.assertIn("broken (no career-ops provider known to the shadow run)", report)


if __name__ == "__main__":
    unittest.main()
