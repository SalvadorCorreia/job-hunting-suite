"""Decides what to put in an application form. Stdlib only, no browser.

Used by bin/apply. Ported from job-hunter (retired 2026-12-02) with the decisions
unchanged. Takes the controls a page reports and the user's answer sheet
(<data root>/data/application-answers.md), returns the
actions to perform and the required questions nothing answers. It never guesses:
an unanswered required question stops the job, so no false statement gets sent.

The name/id hints for Greenhouse, Lever and Dover are adapted from Autofill-Jobs
(MIT, see scripts/vendor/LICENSE-Autofill-Jobs).
"""
import re
from datetime import date
import unicodedata
from pathlib import Path


def _clean(value):
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        value = value[1:-1]
    return value


def parse_note(path):
    """Return (frontmatter dict, body text). Flat YAML only: scalars and lists."""
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---"):
        return {}, text
    parts = text.split("\n---", 1)
    if len(parts) < 2:
        return {}, text
    header, body = parts[0][3:], parts[1].split("\n", 1)[-1]
    data, list_key = {}, None
    for line in header.splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        item = re.match(r"^\s+-\s*(.*)$", line)
        if item and list_key:
            data[list_key].append(_clean(item.group(1)))
            continue
        pair = re.match(r"^([A-Za-z0-9_]+):\s*(.*)$", line)
        if not pair:
            continue
        key, value = pair.group(1), pair.group(2).strip()
        list_key = None
        if value == "":
            data[key], list_key = [], key
        elif value.startswith("[") and value.endswith("]") and not value.startswith("[["):
            inner = value[1:-1].strip()
            data[key] = [_clean(v) for v in inner.split(",")] if inner else []
        else:
            data[key] = _clean(value)
    return data, body


def is_filled(value):
    if isinstance(value, list):
        return any(is_filled(v) for v in value)
    return value not in (None, "", "[[]]", "null", "~")


def section_text(body, heading):
    """Return the text under `## heading`, or None if the heading is absent."""
    match = re.search(rf"^##\s+{re.escape(heading)}\s*$(.*?)(?=^##\s|\Z)", body, re.M | re.S)
    return match.group(1) if match else None

# Ordered: first match wins, so narrow rules come before wide ones.
FIELD_RULES = [
    ("skip", r"indicativo|country.?code|phone.?(prefix|country)|dial.?code"),
    ("future_contact", r"newsletter|marketing|future (opportunit|role|position|job|vacanc)|talent (pool|community)"
                       r"|retention|whatsapp|futur[ao]s? (oportunidade|vaga|contact)|keep (me|my)|job alert"),
    ("consent", r"privacy|privacidade|terms|termos|data.?(processing|protection)|gdpr|rgpd|personal data"
                r"|dados pessoais|i (have )?read|i agree|i acknowledge|li e aceito|consent"),
    ("cover_letter", r"cover.?letter|carta de apresentacao|motivation letter|carta de motivacao"),
    ("cv", r"\bcv\b|resume|curriculum|curriculo"),
    ("email", r"e-?mail|correio eletronico"),
    ("first_name", r"first.?name|given.?name|fname|primeiro nome|nome proprio"),
    ("last_name", r"last.?name|family.?name|surname|lname|apelido|ultimo nome"),
    ("linkedin", r"linkedin"),
    ("github", r"github"),
    ("website", r"portfolio|website|site pessoal|personal site"),
    ("phone", r"phone|telefone|telemovel|mobile|\btel\b"),
    ("birthday", r"birth|nascimento|\bdob\b"),
    ("gender", r"gender|genero|\bsexo\b"),
    ("marital_status", r"marital|personal status|estado civil"),
    ("salary_yearly", r"(salar|remunerac|compensation|\bpay\b).*(annual|year|anual|\bano\b)"
                      r"|(yearly|annual|anual|per year|por ano).*(salar|remunerac|compensation|\bpay\b)"),
    ("salary_monthly", r"salar|remunerac|compensation|pretens"),
    ("available_from", r"availab(le|ility) (from|date)|start date|earliest|data de inicio|disponibilidade|notice period"),
    ("years_experience", r"years?.*experience|anos de experiencia|experience.*years?"),
    ("english_level", r"english|ingles"),
    ("postal_city", r"(postal|\bzip\b).*(city|cidade|localidade)"),
    ("postal_code", r"postal|\bzip\b|codigo postal"),
    ("city", r"\bcity\b|cidade|localidade|\btown\b|concelho|candidate-location"),
    ("country", r"country|\bpais\b"),
    ("location", r"location|localizacao|residencia"),
    ("street", r"street|address|morada|\brua\b|endereco"),
    ("full_name", r"full.?name|nome completo|your name|^name$|^nome$|preferred name"),
    # Last, so every field above wins: a document that is not the CV. A file input with
    # this label never gets the CV; a required one stops the job.
    ("other_document", r"transcript|diploma|certificate of|certificado|grade report|record of grades|"
                       r"passport|passaporte|identity (card|document)|\bid card\b|cartao de cidadao|"
                       r"documento de identificacao|\bphoto\b|\bfoto\b|fotografia|\bimage\b|\bimagem\b|picture|avatar|work sample"),
]
RULES = [(key, re.compile(rx)) for key, rx in FIELD_RULES]
# A box that also states a fact about the person is not a plain consent, even when it
# says "I have read" or "I agree": ticking it would make a claim nobody answered.
CLAIMS = re.compile(r"right to work|work (permit|authori[sz]ation|visa)|authori[sz]ed to work|legally (allowed|entitled)"
                    r"|sponsor|\bvisa\b|eligib|citizen|nationalit|relocat|\bdegree\b|diploma|years? of experience|certificat"
                    r"|criminal|background check|\bresid|autorizacao de (trabalho|residencia)|nacionalidade"
                    r"|licen[cs]ed|driv\w* licen[cs]e|carta de conducao")

AUTOCOMPLETE = {
    "given-name": "first_name", "family-name": "last_name", "name": "full_name",
    "email": "email", "tel": "phone", "street-address": "street", "address-line1": "street",
    "postal-code": "postal_code", "address-level2": "city", "country-name": "country", "bday": "birthday",
}

SYNONYMS = {
    "yes": ["yes", "sim", "ja"],
    "no": ["no", "nao", "nein"],
    "male": ["male", "masculino", "homem", "man"],
    "female": ["female", "feminino", "mulher", "woman"],
    "single": ["single", "solteiro", "solteira"],
    "portugal": ["portugal"],
}


def norm(text):
    """Lowercase, no accents, single spaces."""
    text = unicodedata.normalize("NFKD", str(text or ""))
    text = "".join(c for c in text if not unicodedata.combining(c)).lower()
    return re.sub(r"\s+", " ", text).strip()


def load_answers(path):
    """Read the answer sheet: fields, `## Questions` table and `## Free text`."""
    fields, body = parse_note(path)
    questions = []
    for line in (section_text(body, "Questions") or "").splitlines():
        # A pattern may use | itself, so only the last | separates the answer.
        cells = [c.strip() for c in line.strip().strip("|").rsplit("|", 1)]
        if len(cells) != 2 or cells[0] in ("pattern", "") or set(cells[0]) <= {"-", " "}:
            continue
        questions.append((re.compile(norm(cells[0])), cells[1]))
    return {"fields": fields, "questions": questions, "free_text": (section_text(body, "Free text") or "").strip()}


def classify(control):
    """Return the field key for a control, or None."""
    auto = AUTOCOMPLETE.get(norm(control.get("autocomplete")))
    if auto:
        return auto
    # The visible wording decides first; name and id only when it says nothing.
    for text in (control.get("label"), control.get("name"), control.get("id")):
        text = norm(text)
        if not text:
            continue
        for key, rule in RULES:
            if rule.search(text):
                return key
    return None


def answer_for(question, key, answers):
    """Return (answer, is_free_text). The user's own patterns beat the field rules."""
    text = norm(question)
    for rule, answer in answers["questions"]:
        if rule.search(text):
            if answer == "@free_text":
                return answers["free_text"] or None, True
            return answer, False
    value = answers["fields"].get(key)
    if key and is_filled(value):
        return str(value), False
    return None, False


def match_option(answer, options):
    """Return the option matching the answer, or None. Never picks a near miss."""
    wanted = norm(answer)
    variants = SYNONYMS.get(wanted, [wanted])
    for option in options:
        if norm(option) in variants:
            return option
    if wanted.isdigit():  # "0" fits "0-1 years", not "10+"
        return next((o for o in options if re.match(rf"{wanted}\b", norm(o))), None)
    for option in options:
        words = norm(option).split()
        if any(v in words or (" " in v and v in norm(option)) for v in variants):
            return option
    return None


def same_value(shown, entered):
    """True when a field still holds what was entered, allowing for the formatting a
    page adds (spaces, dashes, a dropped country code); False when it was replaced
    or cut short."""
    a, b = (re.sub(r"[^0-9a-z@]", "", norm(v)) for v in (shown or "", entered or ""))
    if a == b:
        return True
    short, long_ = sorted((a, b), key=len)
    return len(short) >= 6 and long_.endswith(short) and long_[:-len(short)].isdigit() and len(long_) - len(short) <= 4


def plan(controls, answers, cv_path):
    """Return {"actions": [...], "missing": [questions], "free_text": bool}."""
    actions, missing, used_free_text = [], [], False
    groups = {}
    for control in controls:
        kind = control.get("type")
        if kind in ("radio", "checkbox") and control.get("name"):
            groups.setdefault((kind, control["name"]), []).append(control)

    done = set()
    for control in controls:
        if control.get("disabled"):
            continue
        kind, index = control.get("type"), control["i"]
        label = control.get("label") or control.get("name") or control.get("id") or ""
        required = bool(control.get("required"))

        if kind == "file":
            key = classify(control)
            # An unlabelled upload gets the CV only when it is the first and no field is the CV
            # itself: Ashby's "autofill from resume" box would rewrite the form from it.
            cv_field = any(c.get("type") == "file" and classify(c) == "cv" for c in controls)
            if key == "cv" or (key is None and not cv_field
                               and not any(c.get("type") == "file" and c["i"] < index for c in controls)):
                actions.append({"i": index, "do": "file", "value": str(cv_path)})
            elif required:
                missing.append(label)
            continue

        if kind == "yesno":  # only a stored answer decides; nothing is guessed
            answer, free = answer_for(label, classify(control), answers)
            choice = {"yes": "yes", "sim": "yes", "true": "yes", "no": "no", "nao": "no", "false": "no"}.get(norm(answer or ""))
            if choice:
                actions.append({"i": index, "do": "yesno", "value": choice})
            elif required:
                missing.append(label)
            continue

        if kind in ("radio", "checkbox"):
            group = groups.get((kind, control.get("name")), [control])
            if control.get("name") and (kind, control["name"]) in done:
                continue
            if control.get("name"):
                done.add((kind, control["name"]))
            required = any(c.get("required") for c in group)
            if kind == "checkbox" and len(group) == 1:
                # An optional box is an extra agreement, so it stays unticked whatever it says.
                if not required:
                    continue
                custom, _ = answer_for(label, None, answers)
                # Some forms leave the box unlabelled, so its name counts too.
                named = classify({"label": control.get("name")}) or classify({"label": control.get("id")})
                consent = "consent" in (classify(control), named) and not CLAIMS.search(norm(label))
                if consent or (custom and norm(custom) in SYNONYMS["yes"]):
                    actions.append({"i": index, "do": "check"})
                else:
                    missing.append(label)
                continue
            question = control.get("question") or label
            answer, _ = answer_for(question, classify({"label": question}), answers)
            if answer is None or norm(answer) == "skip":
                if required:
                    missing.append(question)
                continue
            option = match_option(answer, [c.get("label") or "" for c in group])
            target = next((c for c in group if option is not None and c.get("label") == option), None)
            if target:
                actions.append({"i": target["i"], "do": "check"})
            elif required:
                missing.append(question)
            continue

        key = classify(control)
        if key == "cv" and any(c.get("type") == "file" for c in controls):
            continue  # a styled stand-in for the real file input
        answer, free = answer_for(label, key, answers)
        if answer is None and key == "full_name":
            first, last = answers["fields"].get("first_name"), answers["fields"].get("last_name")
            answer = f"{first} {last}" if first and last else None
        if answer is None and key == "postal_city":
            code, city = answers["fields"].get("postal_code"), answers["fields"].get("city")
            answer = f"{code} {city}" if code and city else None
        if key == "available_from" and answer and re.fullmatch(r"\d{4}-\d{2}-\d{2}", answer) \
                and answer < date.today().isoformat():
            answer = date.today().isoformat() if kind == "date" else "Immediately"  # a date already past
        if key in ("skip", "cover_letter") and answer is None:
            if required:
                missing.append(label)
            continue
        if answer is None or norm(answer) == "skip":
            if required:
                missing.append(label)
            continue
        if kind == "select":
            option = match_option(answer, control.get("options") or [])
            if option is None:
                if required:
                    missing.append(f"{label} (no option fits '{answer}')")
                continue
            actions.append({"i": index, "do": "select", "value": option})
        elif control.get("role") == "combobox":
            actions.append({"i": index, "do": "combo", "value": answer})
        else:
            iso = re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})", answer)
            if iso and kind != "date":  # European forms; a date input itself wants ISO
                answer = f"{iso[3]}/{iso[2]}/{iso[1]}"
            actions.append({"i": index, "do": "fill", "value": answer})
        used_free_text = used_free_text or free
    return {"actions": actions, "missing": missing, "free_text": used_free_text}


# Which tracker row, which URL, which CV. career-ops owns these files; read only.

def split_row(line):
    """Cells of a markdown table line; an escaped \\| stays inside its cell."""
    cells = re.split(r"(?<!\\)\|", line.strip().strip("|"))
    return [c.strip().replace("\\|", "|") for c in cells]


def read_tracker(root):
    """Return {row number: {column name: cell}} from data/applications.md."""
    path = root / "data/applications.md"
    if not path.exists():
        path = root / "applications.md"
    rows, header = {}, None
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.lstrip().startswith("|"):
            continue
        cells = split_row(line)
        if header is None:
            header = [c.lower() for c in cells]
            continue
        if set("".join(cells)) <= set("-: "):
            continue
        row = dict(zip(header, cells))
        if row.get("#", "").isdigit():
            rows[int(row["#"])] = row
    return rows


def link_url(cell):
    """'[label](https://x)' or a bare URL -> the URL, else ''."""
    match = re.search(r"\]\((https?://[^)\s]+)\)", cell or "") or re.fullmatch(r"\s*(https?://\S+)\s*", cell or "")
    return match.group(1) if match else ""


def inside(root, rel):
    """The file rel names under root, or None if it leaves root or is missing."""
    path = (root / rel.replace("local:", "", 1)).resolve()
    try:
        path.relative_to(root.resolve())
    except ValueError:
        return None
    return path if path.is_file() else None


def find_cv(root, row):
    """The row's CV PDF: the PDF cell when it names a file, else data/pdf-index.tsv
    for the row's report with kind cv (or, in an index without a kind column, a file
    not named cover-*). The last matching index row wins. None when nothing fits:
    the newest file in output/ may belong to another role at the same company."""
    cell = row.get("pdf", "")
    if cell.lower().endswith(".pdf"):
        return inside(root, cell)
    report = re.search(r"\[(\d+)\]", row.get("report", ""))
    index = root / "data/pdf-index.tsv"
    if not report or not index.exists():
        return None
    number, found, columns = int(report.group(1)), None, None
    for line in index.read_text(encoding="utf-8").splitlines():
        cells = line.split("\t")
        if line.startswith("#"):
            columns = [c.strip().split(" ")[0] for c in line.lstrip("# ").split("\t")]
            continue
        entry = dict(zip(columns or ["report", "pdf", "html", "format", "date", "kind"], cells))
        if not entry.get("report", "").isdigit() or int(entry["report"]) != number:
            continue
        kind = entry.get("kind")
        if (kind == "cv") if kind else not Path(entry.get("pdf", "")).name.startswith("cover"):
            found = inside(root, entry.get("pdf", "")) or found
    return found
