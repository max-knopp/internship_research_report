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
  check_reuse_keywords.py   robustness check with keywords on storage and reuse
results/
  replay_log.csv       replay log as used in the report
  reuse_keyword_check.txt   output of the robustness check
```

## Method

The watch list of each case contains the robots.txt file of the host the venture reads and the provider's terms. For each document, `fetch.py` takes the first successful capture of each month from January 2021 to 20 November 2026, and of each quarter for the terms of Google, Kleinanzeigen and the Rheinische Post, which the archive captures several times a month. `replay.py` then goes through the versions of each document in date order.

- For a robots.txt file, it determines whether the file admits the venture's route for all crawlers under the longest-match rule of the Robots Exclusion Protocol, and whether a comment contains a notice on text and data mining or automated access.
- For terms, it extracts the sentences that contain the document's keywords (`src/config.py`) and compares them with those of the preceding version.

A trigger fires when one of these results changes, including when a sentence is reworded without a change in meaning. Any other change is logged as an edit. Whether a trigger changes a code of the screening was decided by the author when coding the affected questions again and is reported in the report, not in the log.

## Reproducing the replay

Python 3.9 or later, standard library only.

```bash
python src/fetch.py        # downloads the 389 captures listed in data/captures.csv to data/wayback/
python src/replay.py       # writes results/replay_log.csv
python src/check_reuse_keywords.py
```

`fetch.py --discover` repeats the sampling against the current archive index instead of using the pinned captures. The result can differ if the archive has changed since November 2026.

### Copies of 20 November 2026

For nine documents, the last version of the series is the copy retrieved directly from the provider on 20 November 2026, which is not held by the Internet Archive and is not redistributed here. `data/final_versions.csv` gives the address and the SHA-256 hash of each copy. With these copies in a folder, the replay reproduces the log in `results/replay_log.csv` exactly:

```bash
python src/replay.py --final path/to/copies
```

Without them, the replay covers 382 of the 391 versions, 146 of the 154 edits and 6 of the 7 triggers. The missing trigger is the amended interface clause of the Arbeitsagentur, which its terms date to 10 November 2026 and which no archived capture shows.

## Notes on the data

- Kleinanzeigen moved from ebay-kleinanzeigen.de to kleinanzeigen.de in 2023. The versions of the old and the new address form one series, joined on 3 May 2023.
- Two captures of Google's terms (October 2022 and January 2023) are the Czech version. They contain no clause on automated access, as do the English versions before July 2024, so they do not affect the triggers. The robustness check skips them.
- The terms of the Rheinische Post were added to the replay on 1 December 2026. Their series ends with the capture of October 2026, which contains the same clauses as the copy retrieved on 27 November 2026.
- The routes in `src/config.py` are example paths of the routes the venture uses, such as a search or a category page.
