# Document corpus and historical replay

Data and code for the internship research report *Scaling the legal assessment of publicly accessible data: A screening and monitoring framework for a third-party signal provider* (Copenhagen Business School, 2026).

The report develops a screening framework for publicly accessible data sources and monitors each adopted source through a watch list of the documents that decided its verdict. This repository contains the index of the governing documents (Appendix A of the report) and the historical replay of the monitoring loop (sections 4.4, 4.5 and 6.2, Tables 3 and A2). It does not contain the documents themselves, which belong to their providers. Every document is linked to its source and, where available, to an archived version in the Internet Archive.

## Contents

```
data/
  documents.csv        governing documents of the five cases (Appendix A), with source and archived version
  captures.csv         the 389 archived versions used in the replay, with their Wayback Machine addresses
  final_versions.csv   SHA-256 hashes of the nine copies retrieved from the providers on 20 November 2026
src/
  config.py            watch-list documents, sampling step, routes and keywords
  common.py            robots.txt evaluation (RFC 9309) and clause extraction
  fetch.py             downloads the archived versions
  replay.py            runs the replay and writes the log
  review_edits.py      lists what changed in every edit, for the manual review of the triggers
results/
  replay_log.csv       replay log as used in the report
  edit_review.txt      one line per edit from review_edits.py --summary (the full listing quotes the documents)
```

## Method

The watch list of each case contains the robots.txt file of the host the venture reads and the provider's terms. For each document, `fetch.py` takes the first successful capture of each month from January 2021 to 20 November 2026, and of each quarter for the terms of Google, Kleinanzeigen and the Rheinische Post, which the archive captures several times a month. `replay.py` then goes through the versions of each document in date order.

- For a robots.txt file, it determines whether the file admits the venture's route for all crawlers under the longest-match rule of the Robots Exclusion Protocol, and whether a comment contains a notice on text and data mining or automated access.
- For terms, it extracts the whole sentences that contain the document's keywords (`src/config.py`) and compares them with those of the preceding version. The keywords cover the three kinds of clause whose change triggers a new assessment: automated access (including the circumvention of protective measures), storage and reuse.

A trigger fires when one of these results changes, including when a sentence is reworded without a change in meaning. Any other change is logged as an edit. Whether a trigger changes a code of the screening was decided by the author when coding the affected questions again and is reported in the report, not in the log.

To check that the triggers miss no relevant change, `review_edits.py` lists for every edit the lines of a robots.txt file or the sentences of the terms that were removed or added, and marks edits that changed only the menus and links around the terms. Each edit without a trigger was read in the full listing, which quotes the documents and is therefore not included here. None changed a clause on automated access, storage or reuse or a robots.txt rule for the venture's route.

## Reproducing the replay

Python 3.9 or later, standard library only.

```bash
python src/fetch.py        # downloads the 389 captures listed in data/captures.csv to data/wayback/
python src/replay.py       # writes results/replay_log.csv
python src/review_edits.py --summary > results/edit_review.txt   # without --summary: the changed text
```

`fetch.py --discover` repeats the sampling against the current archive index instead of using the pinned captures. The result can differ if the archive has changed since November 2026.

### Copies of 20 November 2026

For nine documents, the last version of the series is the copy retrieved directly from the provider on 20 November 2026, which is not held by the Internet Archive and is not redistributed here. `data/final_versions.csv` gives the address and the SHA-256 hash of each copy. With these copies in a folder, the replay reproduces the log in `results/replay_log.csv` exactly:

```bash
python src/replay.py --final path/to/copies
python src/review_edits.py --final path/to/copies --summary > results/edit_review.txt
```

Without them, the replay covers 382 of the 391 versions, 148 of the 153 edits and 9 of the 10 triggers. The missing trigger is the amended interface clause of the Arbeitsagentur, which its terms date to 10 November 2026 and which no archived capture shows.
