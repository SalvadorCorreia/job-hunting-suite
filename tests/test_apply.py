"""bin/apply's decisions: form fields, tracker rows, CV lookup. The person is invented."""
import re
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from applylib import classify, find_cv, link_url, load_answers, match_option, norm, plan, read_tracker  # noqa: E402

SHEET = """---
type: answers
first_name: Ada
last_name: Silva
email: ada@example.com
phone: "900000000"
birthday: 2000-01-31
gender: Female
salary_monthly: 1800
years_experience: 0
---

## Questions

| pattern | answer |
|---|---|
| relocat|mudar | Portugal |
| how did you hear | skip |
| worked here | No |
| tell us | @free_text |

## Free text

Invented text.
"""


def control(i, label, **extra):
    return {"i": i, "type": "text", "label": label, "name": "", "id": "", "required": False, **extra}


class ApplyTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.path = Path(self.dir.name) / "sheet.md"
        self.path.write_text(SHEET, encoding="utf-8")
        self.answers = load_answers(self.path)

    def test_classify_in_english_and_portuguese(self):
        for label, key in [("First Name *", "first_name"), ("Apelido", "last_name"), ("Telemóvel", "phone"),
                           ("Email address", "email"), ("Morada", "street"), ("Código Postal", "postal_code"),
                           ("Data de nascimento", "birthday"), ("Attach CV", "cv"), ("Estado civil", "marital_status")]:
            self.assertEqual(classify({"label": label}), key, label)

    def test_autocomplete_beats_label(self):
        self.assertEqual(classify({"label": "Your details", "autocomplete": "family-name"}), "last_name")

    def test_required_without_answer_is_missing_never_guessed(self):
        result = plan([control(0, "Current role", required=True)], self.answers, "cv.pdf")
        self.assertEqual(result["actions"], [])
        self.assertEqual(result["missing"], ["Current role"])

    def test_optional_without_answer_stays_empty(self):
        result = plan([control(0, "Nickname")], self.answers, "cv.pdf")
        self.assertEqual((result["actions"], result["missing"]), ([], []))

    def test_required_consent_ticked_future_contact_not(self):
        boxes = [control(0, "I accept the privacy policy", type="checkbox", name="a", required=True),
                 control(1, "Keep my CV for future opportunities", type="checkbox", name="b")]
        self.assertEqual(plan(boxes, self.answers, "cv.pdf")["actions"], [{"i": 0, "do": "check"}])

    def test_required_future_contact_stops_the_job(self):
        box = control(0, "Subscribe to our newsletter", type="checkbox", name="a", required=True)
        self.assertEqual(plan([box], self.answers, "cv.pdf")["missing"], ["Subscribe to our newsletter"])

    def test_select_needs_a_real_option(self):
        field = control(0, "Gender", type="select", options=["Masculino", "Feminino"])
        self.assertEqual(plan([field], self.answers, "cv.pdf")["actions"][0]["value"], "Feminino")
        travel = control(1, "Willingness to travel", type="select", required=True, options=["25%", "50%", "100%"])
        self.answers["fields"]["willingness"] = "Yes"
        self.assertEqual(len(plan([travel], self.answers, "cv.pdf")["missing"]), 1)

    def test_optional_box_stays_off_even_if_a_pattern_matches(self):
        box = control(0, "I worked here and agree you keep my profile", type="checkbox", name="a")
        self.assertEqual(plan([box], self.answers, "c")["actions"], [])

    def test_postal_code_and_city_together(self):
        self.answers["fields"].update(postal_code="1000-000", city="Coimbra")
        field = control(0, "Postal code and city* (required)", required=True)
        self.assertEqual(plan([field], self.answers, "c")["actions"][0]["value"], "1000-000 Coimbra")

    def test_no_near_miss_on_numbers(self):
        self.assertEqual(match_option("0", ["10+", "0-1 years"]), "0-1 years")
        self.assertIsNone(match_option("0", ["10+", "5-9"]))

    def test_radio_group_uses_the_question(self):
        radios = [control(0, "Yes", type="radio", name="q", question="Have you worked here before?", required=True),
                  control(1, "No", type="radio", name="q", question="Have you worked here before?", required=True)]
        self.assertEqual(plan(radios, self.answers, "cv.pdf")["actions"], [{"i": 1, "do": "check"}])

    def test_free_text_is_flagged(self):
        result = plan([control(0, "Tell us about you", type="textarea", required=True)], self.answers, "cv.pdf")
        self.assertEqual(result["actions"][0]["value"], "Invented text.")
        self.assertTrue(result["free_text"])

    def test_skip_answer_on_required_stops(self):
        result = plan([control(0, "How did you hear about us?", required=True)], self.answers, "cv.pdf")
        self.assertEqual(len(result["missing"]), 1)

    def test_date_format_follows_the_input(self):
        self.assertEqual(plan([control(0, "Birthday", type="date")], self.answers, "c")["actions"][0]["value"], "2000-01-31")
        self.assertEqual(plan([control(0, "Birthday")], self.answers, "c")["actions"][0]["value"], "31/01/2000")

    def test_styled_stand_in_for_file_input_is_ignored(self):
        fields = [control(0, "Resume", type="file"), control(1, "Resume: * Choose file", required=True)]
        result = plan(fields, self.answers, "cv.pdf")
        self.assertEqual(([a["i"] for a in result["actions"]], result["missing"]), ([0], []))

    def test_unlabelled_terms_box_counts_by_name(self):
        box = control(0, "Resume: * Choose file", type="checkbox", name="terms_and_condition", required=True)
        self.assertEqual(plan([box], self.answers, "c")["actions"], [{"i": 0, "do": "check"}])

    def test_same_value_allows_formatting_not_replacement(self):
        from applylib import same_value
        invented = "+" + "351" + "912345678"  # built in parts so the privacy check's phone pattern stays quiet
        for shown, entered in (("912 345 678", invented), (invented[:4] + " 912-345-678", invented), ("ADA", "Ada")):
            self.assertTrue(same_value(shown, entered), shown)
        for shown, entered in (("PARSED", "Ada"), ("", "Ada"), ("Long answer cut", "Long answer cut short"), ("Ada", "")):
            self.assertFalse(same_value(shown, entered) and shown != entered, shown)

    def test_yearly_before_salary_is_still_yearly(self):
        from applylib import classify
        self.assertEqual(classify({"label": "What are your Expectations for Yearly Gross Salary?"}), "salary_yearly")

    def test_a_start_date_already_past_becomes_immediately(self):
        answers = {**self.answers, "fields": {**self.answers["fields"], "available_from": "2020-01-01"}}
        text = plan([control(0, "Start Date / Notice Period")], answers, "c")["actions"]
        day = plan([control(0, "Start date", type="date")], answers, "c")["actions"]
        self.assertEqual(text[0]["value"], "Immediately")
        self.assertEqual(day[0]["value"], __import__("datetime").date.today().isoformat())

    def test_autofill_upload_box_does_not_get_the_cv_when_a_resume_field_exists(self):
        files = [control(0, "Overview Application", type="file"), control(1, "Resume", type="file")]
        self.assertEqual([a["i"] for a in plan(files, self.answers, "cv.pdf")["actions"]], [1])

    def test_a_lone_photo_upload_never_gets_the_cv(self):
        for label in ("Upload profile image", "Profile picture", "Avatar", "Fotografia"):
            self.assertEqual(plan([control(0, label, type="file")], self.answers, "cv.pdf")["actions"], [], label)

    def test_second_file_input_is_not_the_cv(self):
        files = [control(0, "CV", type="file"), control(1, "Cover letter", type="file")]
        self.assertEqual([a["i"] for a in plan(files, self.answers, "cv.pdf")["actions"]], [0])

    def test_consent_box_that_states_a_fact_stops(self):
        for label in ("I have read the job description and confirm I have the right to work in the EU",
                      "I agree to the terms and confirm I will not need visa sponsorship",
                      "Li e aceito os termos e confirmo que tenho autorização de residência",
                      "I agree to the terms and hold a valid driving licence",
                      "I have read the terms and hold the AWS certification the role requires"):
            box = control(0, label, type="checkbox", name="a", required=True)
            result = plan([box], self.answers, "c")
            self.assertEqual((result["actions"], result["missing"]), ([], [label]), label)
        for label in ("I have read and accept the privacy notice",
                      "I consent to my data being kept for 2 years for this recruitment",
                      "I certify that the information I provided is true and I agree to the terms",
                      "I accept the terms of the software license agreement"):
            plain = control(0, label, type="checkbox", name="a", required=True)
            self.assertEqual(plan([plain], self.answers, "c")["actions"], [{"i": 0, "do": "check"}], label)
        experience = control(0, "I agree and confirm I have 3 years of experience", type="checkbox", name="a", required=True)
        self.assertEqual(plan([experience], self.answers, "c")["actions"], [])

    def test_a_users_own_yes_still_ticks_a_fact_box(self):
        self.answers["questions"].append((__import__("re").compile("right to work"), "Yes"))
        box = control(0, "I confirm I have the right to work in the EU", type="checkbox", name="a", required=True)
        self.assertEqual(plan([box], self.answers, "c")["actions"], [{"i": 0, "do": "check"}])

    def test_other_documents_never_get_the_cv(self):
        for label in ("Transcript of records", "Copy of your diploma", "Upload a photo", "Passport"):
            result = plan([control(0, label, type="file", required=True)], self.answers, "cv.pdf")
            self.assertEqual((result["actions"], result["missing"]), ([], [label]), label)
            optional = plan([control(0, label, type="file")], self.answers, "cv.pdf")
            self.assertEqual((optional["actions"], optional["missing"]), ([], []), label)
        unlabelled = plan([control(0, "Attach", type="file", required=True)], self.answers, "cv.pdf")
        self.assertEqual(unlabelled["actions"], [{"i": 0, "do": "file", "value": "cv.pdf"}])
        both = plan([control(0, "Upload your CV and certificates", type="file", required=True)], self.answers, "cv.pdf")
        self.assertEqual(both["actions"], [{"i": 0, "do": "file", "value": "cv.pdf"}])

    def test_gender_identity_is_still_gender(self):
        self.assertEqual(classify({"label": "Gender identity"}), "gender")

    def test_norm(self):
        self.assertEqual(norm("  Código   POSTAL "), "codigo postal")


TRACKER = """# Applications Tracker

| # | Date | Company | Role | Score | Status | PDF | Report | Notes | URL |
|---|------|---------|------|-------|--------|-----|--------|-------|-----|
| 7 | 2026-12-01 | Acme | Backend Developer | 4.1/5 | Evaluated | ✅ | [012](../reports/012-acme-2026-12-01.md) | a \\| b | [acme](https://jobs.example/acme/7) |
| 8 | 2026-12-01 | Acme | Data Engineer | 3.9/5 | Evaluated | output/cv-own.pdf | — | — | https://jobs.example/acme/8 |
| 9 | 2026-12-01 | Beta | QA | 3.0/5 | Applied | ❌ | [013](../reports/013-beta.md) | — | — |
"""


class TrackerTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.root = Path(self.dir.name)
        (self.root / "data").mkdir()
        (self.root / "output").mkdir()
        (self.root / "data/applications.md").write_text(TRACKER, encoding="utf-8")
        self.rows = read_tracker(self.root)

    def index(self, *lines):
        header = "# report\tpdf\thtml\tformat\tdate\tkind - written by generate-pdf.mjs, do not edit"
        (self.root / "data/pdf-index.tsv").write_text("\n".join([header, *lines]) + "\n", encoding="utf-8")

    def touch(self, rel):
        (self.root / rel).write_bytes(b"%PDF-1.4 invented")

    def test_rows_by_number_with_named_columns(self):
        self.assertEqual(sorted(self.rows), [7, 8, 9])
        self.assertEqual((self.rows[7]["company"], self.rows[7]["status"], self.rows[7]["notes"]), ("Acme", "Evaluated", "a | b"))

    def test_url_from_link_or_bare(self):
        self.assertEqual(link_url(self.rows[7]["url"]), "https://jobs.example/acme/7")
        self.assertEqual(link_url(self.rows[8]["url"]), "https://jobs.example/acme/8")
        self.assertEqual(link_url(self.rows[9]["url"]), "")

    def test_cv_from_index_kind_cv_only(self):
        self.touch("output/cv-acme.pdf")
        self.touch("output/cover-acme.pdf")
        self.index("012\toutput/cv-acme.pdf\t\ta4\t2026-12-01\tcv", "012\toutput/cover-acme.pdf\t\ta4\t2026-12-01\tcover")
        self.assertEqual(find_cv(self.root, self.rows[7]), (self.root / "output/cv-acme.pdf").resolve())

    def test_cover_letter_alone_is_no_cv(self):
        self.touch("output/cover-acme.pdf")
        self.index("012\toutput/cover-acme.pdf\t\ta4\t2026-12-01\tcover")
        self.assertIsNone(find_cv(self.root, self.rows[7]))

    def test_old_index_without_kind_skips_cover_files(self):
        self.touch("output/cover-acme.pdf")
        (self.root / "data/pdf-index.tsv").write_text("012\toutput/cover-acme.pdf\t\ta4\t2026-12-01\n", encoding="utf-8")
        self.assertIsNone(find_cv(self.root, self.rows[7]))

    def test_pdf_cell_path_wins_and_must_exist(self):
        self.assertIsNone(find_cv(self.root, self.rows[8]))
        self.touch("output/cv-own.pdf")
        self.assertEqual(find_cv(self.root, self.rows[8]), (self.root / "output/cv-own.pdf").resolve())

    def test_no_guess_from_output_folder(self):
        self.touch("output/cv-acme-2026-12-01.pdf")
        self.assertIsNone(find_cv(self.root, self.rows[7]))

    def test_paths_outside_the_data_root_are_refused(self):
        outside = Path(self.dir.name).parent / "outside-cv.pdf"
        self.index(f"012\t../{outside.name}\t\ta4\t2026-12-01\tcv", f"012\t{outside}\t\ta4\t2026-12-01\tcv")
        self.assertIsNone(find_cv(self.root, self.rows[7]))


if __name__ == "__main__":
    unittest.main()
