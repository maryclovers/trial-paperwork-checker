import random
import sys
from datetime import date
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))
from check import check_folder, is_blank, read_date, which_document
from make_folders import tidy_folder, write

OPENS = date(2027, 2, 1)


@pytest.fixture
def site(tmp_path):
    """gives back a function that changes one tidy folder and says what the checker found."""
    def check(change=lambda docs, lead, second: None, trial="HULL-PATCH-01", number=0):
        docs, lead, second, say = tidy_folder(number, random.Random(1))
        change(docs, lead, second)
        write([(docs,)], tmp_path / "f")
        return check_folder(tmp_path / "f" / "site_01", trial, OPENS)
    return check


@pytest.mark.parametrize("number", range(4))
def test_a_tidy_folder_raises_nothing_in_any_date_style(site, number):
    assert site(number=number) == []


def test_every_document_is_noticed_when_it_goes(site):
    docs, *_ = tidy_folder(0, random.Random(1))
    for name in docs:
        found = site(lambda d, *_: d.pop(name))
        assert ("missing", name) in [(p["kind"], p["document"]) for p in found]


def test_a_missing_ethics_letter_says_versions_were_not_checked(site):
    found = site(lambda d, *_: d.pop("Ethics Approval Letter"))
    assert "could not check any versions" in found[0]["detail"]


def test_a_new_person_needs_their_own_paperwork(site):
    found = site(lambda d, *_: d["Delegation Log"].update({"Person 3": "Nurse New"}))
    assert [p["document"] for p in found] == ["Curriculum Vitae, Nurse New", "GCP Certificate, Nurse New"]


def test_insurance_that_ends_on_opening_day_is_fine(site):
    assert site(lambda d, *_: d["Insurance Certificate"].update({"Valid until": "1 February 2027"})) == []
    assert site(lambda d, *_: d["Insurance Certificate"].update({"Valid until": "31 January 2027"}))[0]["kind"] == "out of date"


def test_a_document_i_do_not_know_is_mentioned(site):
    found = site(lambda d, *_: d.update({"Parking Permit": {"Trial": "HULL-PATCH-01"}}))
    assert [p["kind"] for p in found] == ["not on the checklist"]


def test_a_date_i_cannot_read_is_never_ignored(site):
    found = site(lambda d, *_: d["Protocol"].update({"Date": "sometime in June"}))
    assert [p["kind"] for p in found] == ["date I cannot read"]


def test_small_helpers():
    assert read_date("03/04/2026") == date(2026, 4, 3)  # day first, this is a UK trial
    assert is_blank("____ ____") and is_blank("") and is_blank(None) and not is_blank("A. Cole")
    assert which_document("patient information SHEET") == "Participant Information Sheet"
