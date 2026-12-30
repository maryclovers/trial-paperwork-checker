"""makes up 10 site folders for one invented trial and breaks 9 of them.

the hospitals, the people and the trial do not exist. the documents only hold what a checker would look at.
i vary the titles and the date styles on purpose, because no two sites file things the same way.
"""
import json
import random
import shutil
from datetime import date, timedelta
from pathlib import Path

from docx import Document

TRIAL = "HULL-PATCH-01"
OPENS = date(2027, 2, 1)  # the day the site wants to start
APPROVED = {"Protocol": ("3.0", date(2026, 6, 10)), "Investigator's Brochure": ("5.0", date(2026, 8, 3)),
            "Participant Information Sheet": ("2.1", date(2026, 7, 20)), "Informed Consent Form": ("2.0", date(2026, 7, 20))}
OTHER_NAMES = {"Protocol": "Clinical Trial Protocol", "Participant Information Sheet": "Participant Information Leaflet",
               "Informed Consent Form": "Consent Form", "Ethics Approval Letter": "REC Favourable Opinion",
               "Site Agreement": "Model Non-Commercial Agreement", "Delegation Log": "Delegation of Duties Log",
               "GCP Certificate": "Good Clinical Practice Certificate", "MHRA Authorisation": "Clinical Trial Authorisation"}
STAFF = [["Dr Amara Cole", "Sister Joan Pike"], ["Dr Ravi Menon", "Tom Ashby"], ["Dr Helen Marsh", "Ngozi Eze"], ["Dr Piotr Zielak", "Maya Lunn"],
         ["Dr Sian Rees", "Callum Orr"], ["Dr Yusuf Demir", "Beth Harlow"], ["Dr Laura Finch", "Obi Nwosu"], ["Dr Karl Brandt", "Priti Shah"],
         ["Dr Ines Costa", "Rhys Vaughan"], ["Dr Owen Tait", "Lily Chen"]]
STYLES = [lambda d: f"{d.day} {d:%B %Y}", lambda d: f"{d:%d/%m/%Y}", lambda d: f"{d:%d %b %Y}", lambda d: d.isoformat()]


def tidy_folder(number, rng):
    """a folder with nothing wrong. each document is just a list of lines."""
    lead, second = STAFF[number]
    say = STYLES[number % 4]
    signed = lambda who, on: {"Signed": who, "Date signed": say(on)}
    docs = {}
    for name, (version, dated) in APPROVED.items():
        docs[name] = {"Trial": TRIAL, "Version": version, "Date": say(dated)}
    docs["Protocol"] |= signed(lead, date(2026, 9, 1) + timedelta(days=rng.randint(0, 60)))
    docs["Participant Information Sheet"]["Dose"] = docs["Protocol"]["Dose"] = "54 mg patch once a day"
    letter = {"Trial": TRIAL, "Date": say(date(2026, 8, 14))}
    letter |= {f"Approved, {name}": f"version {v}, {say(d)}" for name, (v, d) in APPROVED.items()}
    docs["Ethics Approval Letter"] = letter | signed("Chair of the committee", date(2026, 8, 14))
    docs["MHRA Authorisation"] = {"Trial": TRIAL, "Date": say(date(2026, 8, 28))} | signed("Clinical Trials Unit", date(2026, 8, 28))
    docs["Site Agreement"] = {"Trial": TRIAL, "Date": say(date(2026, 10, 5))} | signed("Head of Research", date(2026, 10, 12))
    docs["Insurance Certificate"] = {"Trial": TRIAL, "Date": say(date(2026, 8, 1)), "Valid until": say(date(2027, 7, 31))}
    docs["Delegation Log"] = {"Trial": TRIAL, "Date": say(date(2026, 11, 2)), "Person 1": lead, "Person 2": second} | signed(lead, date(2026, 11, 2))
    for person in (lead, second):
        on = date(2026, 1, 1) + timedelta(days=rng.randint(0, 250))
        docs[f"Curriculum Vitae, {person}"] = {"Name": person, "Date": say(on)} | signed(person, on)
        docs[f"GCP Certificate, {person}"] = {"Name": person, "Date": say(date(2025, 8, 1) + timedelta(days=rng.randint(0, 400)))}
    docs["Pharmacy Manual"] = {"Trial": TRIAL, "Version": "1.2", "Date": say(date(2026, 9, 9))}
    docs["Unblinding Procedure"] = {"Trial": TRIAL, "Version": "1.0", "Date": say(date(2026, 9, 9))}
    return docs, lead, second, say


def break_folders(folders):
    """29 mistakes. the last three kinds are ones i did not write a check for, to see what gets past it."""
    key = []

    def note(n, document, kind):
        key.append({"folder": f"site_{n + 1:02d}", "document": document, "kind": kind})

    def drop(n, document):
        folders[n][0].pop(document)
        note(n, document, "missing")

    def unsign(n, document):
        folders[n][0][document]["Signed"] = "____________"
        folders[n][0][document]["Date signed"] = ""
        note(n, document, "not signed")

    def old_version(n, document, version, dated):
        folders[n][0][document] |= {"Version": version, "Date": folders[n][3](dated)}
        note(n, document, "wrong version")

    def expire(n, document, line, on):
        folders[n][0][document][line] = folders[n][3](on)
        note(n, document, "out of date")

    # folder 1 stays perfect
    drop(1, "Unblinding Procedure"); unsign(1, "Protocol"); old_version(1, "Participant Information Sheet", "2.0", date(2026, 5, 2))
    drop(2, f"GCP Certificate, {folders[2][2]}"); expire(2, "Insurance Certificate", "Valid until", date(2026, 12, 31)); unsign(2, "Delegation Log")
    expire(3, f"GCP Certificate, {folders[3][1]}", "Date", date(2024, 3, 11)); old_version(3, "Informed Consent Form", "1.0", date(2026, 2, 8)); drop(3, "MHRA Authorisation")
    folders[4][0]["Pharmacy Manual"]["Trial"] = "HULL-PATCH-02"; note(4, "Pharmacy Manual", "another trial's document")
    unsign(4, f"Curriculum Vitae, {folders[4][2]}"); expire(4, "Investigator's Brochure", "Date", date(2025, 6, 1))
    drop(5, "Site Agreement"); old_version(5, "Protocol", "2.0", date(2026, 1, 15)); expire(5, f"Curriculum Vitae, {folders[5][1]}", "Date", date(2023, 4, 4))
    folders[6][0]["Site Agreement"]["Date signed"] = folders[6][3](date(2026, 9, 1)); note(6, "Site Agreement", "signed before it was written")
    drop(6, f"Curriculum Vitae, {folders[6][2]}"); unsign(6, "Ethics Approval Letter")
    expire(7, "Insurance Certificate", "Valid until", date(2026, 7, 31)); drop(7, "Pharmacy Manual"); old_version(7, "Investigator's Brochure", "4.0", date(2026, 3, 3))
    folders[8][0]["Insurance Certificate"]["Trial"] = "COAST-07"; note(8, "Insurance Certificate", "another trial's document")
    drop(8, "Participant Information Sheet"); unsign(8, "MHRA Authorisation")
    folders[9][0]["Protocol"]["Date signed"] = folders[9][3](date(2026, 5, 30)); note(9, "Protocol", "signed before it was written")
    drop(9, "Delegation Log")

    folders[3][0]["Site Agreement"]["Signed"] = "TBC"; note(3, "Site Agreement", "placeholder instead of a signature")
    folders[5][0]["Delegation Log"]["Signed"] = folders[5][2]; note(5, "Delegation Log", "signed by the wrong person")
    folders[7][0]["Participant Information Sheet"]["Dose"] = "81 mg patch once a day"; note(7, "Participant Information Sheet", "says a different dose from the protocol")
    return key


def write(folders, out):
    out = Path(out)
    shutil.rmtree(out, ignore_errors=True)
    for n, (docs, *_) in enumerate(folders):
        place = out / f"site_{n + 1:02d}"
        place.mkdir(parents=True)
        for number, (name, lines) in enumerate(docs.items(), start=1):
            kind, _, person = name.partition(", ")
            title = OTHER_NAMES.get(kind, kind) if n % 2 else kind
            page = Document()
            page.add_heading(title, level=1)
            page.add_paragraph("Made up for a portfolio project. Nobody in it is real.")
            for label, value in lines.items():
                page.add_paragraph(f"{label}: {value}")
            page.save(place / f"{number:02d} {title}{' ' + person if person else ''}.docx")


if __name__ == "__main__":
    rng = random.Random(14)
    folders = [tidy_folder(n, rng) for n in range(10)]
    key = break_folders(folders)
    write(folders, "folders")
    Path("answer_key.json").write_text(json.dumps(key, indent=1))
    print(f"10 folders, {len(key)} mistakes, 1 folder with nothing wrong")
