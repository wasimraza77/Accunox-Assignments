# AccuKnox Assignments

## Assignment 1

Three Python command-line programs cover API retrieval and SQLite storage,
score analysis and visualization, and CSV import. Run commands from this repository's root.

### Setup

Python 3.10 or later is required.

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r assignment1/requirements.txt
```

### Reproducible demonstration

The books script defaults to the public Open Library Search API:
https://openlibrary.org/search.json?q=python&limit=10&fields=title,author_name,first_publish_year

Run `.\.venv\Scripts\python assignment1/books.py` to fetch ten search results.
The adapter reads `docs`, joins `author_name`, and uses `first_publish_year` as
the publication year of the work (not a particular edition). Records missing
authors or a year are skipped and counted. This is a limited sample, not an
import of every search result. No API key is needed.

No student-score API endpoint was provided in the assessment. The included synthetic fixtures
can be served over HTTP for a local demonstration. The scores task uses this
mock API; the books task uses the external API above. A supplied scores endpoint
can replace the mock via `--url` if it follows the documented schema.

In one terminal, start the sample HTTP server:

```powershell
.\.venv\Scripts\python -m http.server 8000 --bind 127.0.0.1 --directory assignment1/sample_api
```

In another terminal:

```powershell
.\.venv\Scripts\python assignment1/books.py --source standard --url http://127.0.0.1:8000/books.json
.\.venv\Scripts\python assignment1/scores.py --url http://127.0.0.1:8000/scores.json
.\.venv\Scripts\python assignment1/import_users.py --csv assignment1/users.csv
```

Expected results with a fresh database: two stored books displayed, average score **80.00**, a bar chart
at `assignment1/output/scores.png`, and two users stored. Stop the server with Ctrl+C.
Database and chart paths can be changed with `--database` and `--chart` respectively.

### Input contracts and assumptions

- Books API in `--source standard` mode: JSON array with nonempty `title`, `author`, and integer `publication_year` (1–9999). The default Open Library mode maps its response as described above.
- Scores API: JSON array with nonempty `name` and finite numeric `score` (0–100). Each record is one student's test result and contributes equally to the mean. Empty datasets fail clearly.
- CSV: UTF-8, with `name` and `email` headers. Email validation checks basic structure only; it does not verify deliverability. Emails are normalized to lowercase.
- Repeated book imports preserve unique title/author/year combinations. User imports update names by email; the last occurrence of an email wins. Records absent from later inputs remain stored.
- All input rows are validated before database changes. SQL uses parameters; imports use transactions. HTTP requests time out after 15 seconds. Inputs are assumed small enough to fit in memory.
- Synthetic sample data is for demonstration, not a claim of real student or user information.

### Submission items still needed

Add links to your own most complex Python code and database code, as requested by the assessment.
Review and understand all code before submission; the assessment explicitly restricts ChatGPT use.

### Verification

```powershell
.\.venv\Scripts\python -m unittest discover -s assignment1 -p "test_*.py" -v
```

Tests use a real local HTTP server and temporary SQLite databases. They check
book response mapping and repeat imports, the score average and PNG creation,
invalid scores, user updates, and rejection of an invalid CSV batch without partial writes.

Verified on December 6, 2026 with Python 3.12: all four tests passed; the live
Open Library request stored ten books; sample scores averaged 80.00 and produced
a visually checked chart; the CSV import stored two users. Outputs are generated
locally under `assignment1/output/` and excluded from Git.

### Assistance disclosure

Implementation, documentation, and tests were developed with AI assistance.
Do not present this repository as independently written work.
