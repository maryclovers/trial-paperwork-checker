"""python check.py folders/site_02

reads every document in a site folder and lists what would stop the trial opening there.
it only ever makes a list. a person reads it and decides.
"""
import csv
import re
import sys
from datetime import date, datetime
from pathlib import Path

from docx import Document

HERE = Path(__file__).parent
with open(HERE / "checklist.csv", newline="") as file:
    CHECKLIST = list(csv.DictReader(file))
DATE_STYLES = ["%d %B %Y", "%d/%m/%Y", "%d %b %Y", "%Y-%m-%d"]


def read_date(text):
    for style in DATE_STYLES:
        try:
            return datetime.strptime(text.strip(), style).date()
        except ValueError:
            continue
    return None


def which_document(title):
    """a site might call the consent form three different things, so i look at every name on the checklist."""
    plain = title.lower().replace("’", "'").strip()
    for item in CHECKLIST:
        names = [item["document"], *item["also_called"].split(";")]
        if plain in [n.lower() for n in names]:
            return item["document"]
    return None


def read_document(path):
    paragraphs = [p.text.strip() for p in Document(path).paragraphs if p.text.strip()]
    lines = dict(line.split(":", 1) for line in paragraphs[1:] if ":" in line)
    lines = {label.strip(): value.strip() for label, value in lines.items()}
    return {"file": path.name, "kind": which_document(paragraphs[0]), "title": paragraphs[0], "lines": lines}


def is_blank(value):
    return not re.sub(r"[_.\s-]", "", value or "")


def years_later(day, years):
    try:
        return day.replace(year=day.year + years)
    except ValueError:  # 29 February
        return day.replace(year=day.year + years, day=28)


def check_folder(folder, trial, opens):
    documents = [read_document(p) for p in sorted(Path(folder).glob("*.docx"))]
    problems = []

    def problem(kind, what, detail, file=""):
        problems.append({"kind": kind, "document": what, "detail": detail, "file": file})

    for d in documents:
        if d["kind"] is None:
            problem("not on the checklist", d["title"], "I do not know what this is, so I have not checked it.", d["file"])
    by_kind = {}
    for d in documents:
        by_kind.setdefault(d["kind"], []).append(d)

    # the ethics letter says which versions were approved, so that is what i compare against
    letter = by_kind.get("Ethics Approval Letter", [{"lines": {}}])[0]["lines"]
    approved = {}
    for label, value in letter.items():
        found = re.match(r"version (\S+), (.+)", value)
        if label.startswith("Approved, ") and found:
            approved[label.removeprefix("Approved, ")] = found.groups()

    if letter and not approved:
        problem("cannot check", "Ethics Approval Letter", "It does not list any approved versions, so I could not check the versions.")

    # everyone on the delegation log needs their own CV and their own GCP certificate
    log = by_kind.get("Delegation Log", [{"lines": {}}])[0]["lines"]
    team = [value for label, value in log.items() if label.startswith("Person")]

    for item in CHECKLIST:
        name = item["document"]
        here = by_kind.get(name, [])
        if item["one_each_person"] == "yes":
            have = {d["lines"].get("Name") for d in here}
            for person in team:
                if person not in have:
                    problem("missing", f"{name}, {person}", f"{person} is on the delegation log and has no {name}.")
            if not team and not here:
                problem("missing", name, f"There is no {name} for anybody.")
        elif not here:
            also = " I could not check any versions without it." if name == "Ethics Approval Letter" else ""
            also = " I could not check who needs a CV or a certificate without it." if name == "Delegation Log" else also
            problem("missing", name, f"There is no {name}.{also}")

        for d in here:
            lines = d["lines"]
            label = f"{name}, {lines['Name']}" if "Name" in lines else name
            dated = read_date(lines.get("Date", ""))
            if dated is None:
                problem("date I cannot read", label, f"The date says '{lines.get('Date', '')}'.", d["file"])
            if "Trial" in lines and lines["Trial"] != trial:
                problem("another trial's document", label, f"It says {lines['Trial']} and this trial is {trial}.", d["file"])
            if item["needs_signature"] == "yes":
                if is_blank(lines.get("Signed")) or is_blank(lines.get("Date signed")):
                    problem("not signed", label, "The signature or its date is blank.", d["file"])
                elif dated and (signed := read_date(lines["Date signed"])) and signed < dated:
                    problem("signed before it was written", label, f"Signed {signed:%d %b %Y} and dated {dated:%d %b %Y}.", d["file"])
            if item["on_approval_letter"] == "yes" and name in approved and lines.get("Version") != approved[name][0]:
                problem("wrong version", label, f"The folder has version {lines.get('Version')} and the ethics committee approved {approved[name][0]}.", d["file"])
            if "Valid until" in lines and (ends := read_date(lines["Valid until"])) and ends < opens:
                problem("out of date", label, f"It ran out on {ends:%d %b %Y}, before the site opens.", d["file"])
            if item["runs_out_after_years"] and dated and years_later(dated, int(item["runs_out_after_years"])) < opens:
                problem("out of date", label, f"It is dated {dated:%d %b %Y} and the limit is {item['runs_out_after_years']} year(s).", d["file"])
    return problems


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    found = check_folder(folder, trial="HULL-PATCH-01", opens=date(2027, 2, 1))
    print(f"{folder.name}: {len(found)} things to sort out" if found else f"{folder.name}: nothing found. A person still needs to read it and sign it off.")
    for p in found:
        print(f"  {p['kind'].upper():30} {p['document']}\n{'':33}{p['detail']}")
