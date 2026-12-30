# Trial paperwork checker

A hospital cannot start a clinical trial until its paperwork is complete, and there is a lot of it. The signed protocol, the right version of the consent form, a CV and a training certificate for every single person who will touch the trial. Somebody goes through that folder by hand and it only takes one certificate that ran out last month to hold the whole thing up. So I built a checker that goes through the folder first and gives that person a list.

It does not approve anything. When it finds nothing it says "nothing found, a person still needs to read it and sign it off", because that is the truth.

## How it did

I made up 10 hospital folders for a trial that does not exist, and I hid 29 mistakes in 9 of them. The checker found 26. It raised nothing on the folder that was perfect, and nothing that was not really a mistake.

The 3 it missed are the interesting ones, and I put them in knowing I had not written a check for them. I wanted to see what gets past it.

One was "TBC" typed where the signature should be. It is not blank, so the checker believed it. One was a delegation log signed by the wrong person. And one was an information leaflet that said 81 mg when the protocol says 54, and that is the one I would worry about, because the document is there, the version number is right, and the patient is reading the wrong dose. A checklist will never catch that. A person reading it will.

## How it works

`checklist.csv` has the 13 documents, and I took the list from the essential records table in ICH E6(R3), which is the international guideline for running trials. The ones I used are marked there as needing to be in place before a trial starts. It is a spreadsheet so that somebody who does not code can change it.

I did not type the right version numbers in anywhere. The ethics approval letter lists exactly which versions the committee approved, so the checker reads that letter and compares everything against it. Same with the people. It reads the delegation log to find out who is on the team, then looks for a CV and a certificate for each of them. If the letter or the log is missing then it says what it could not check, because staying quiet about that would look like a pass.

The titles and the dates are messy on purpose. One site says Participant Information Sheet and the next says Leaflet, one writes 3 March and the next writes 03/03.

## What to know before trusting it

These folders are made up by me and they are much neater than real ones. The documents are Word files with clear labels. Real ones are scans with a wet signature, and this cannot read those yet. The 2 year limits for CVs and training certificates are my settings, sponsors have their own rules. And 26 out of 29 depends on the mistakes I chose to hide.

## Run it

```bash
pip install -r requirements.txt
python check.py folders/site_02      # one folder
python evaluate.py                   # all 10, marked against the answer key
python -m pytest
```

`make_folders.py` makes the folders again from nothing.

Built by Clovers Akitoye with AI-assisted development. The checklist follows the [ICH E6(R3) guideline](https://database.ich.org/sites/default/files/ICH%20E6%28R3%29_Step4_FinalConsolidatedGuideline_2026_0616_.pdf), Appendix C.
