import argparse
import sqlite3
from common import fetch_records, output_path, required_text
DEFAULT_URL = 'https://openlibrary.org/search.json?q=python&limit=10&fields=title,author_name,first_publish_year'


def run(url, database, source='standard'):
    rows = []
    records = fetch_records(url, 'docs' if source == 'openlibrary' else None)
    skipped = 0
    for record in records:
        if source == 'openlibrary':
            authors = record.get('author_name')
            year = record.get('first_publish_year')
            if not authors or year is None:
                skipped += 1
                continue
            if not isinstance(authors, list) or not all(isinstance(a, str) for a in authors):
                raise ValueError('author_name must be a list of author names')
            record = {'title': record.get('title'), 'author': ', '.join(authors), 'publication_year': year}
        year = record.get('publication_year')
        if type(year) is not int or not 1 <= year <= 9999:
            raise ValueError('publication_year must be an integer between 1 and 9999')
        rows.append((required_text(record, 'title'), required_text(record, 'author'), year))
    if not rows:
        raise ValueError('API returned no complete books to store')
    connection = sqlite3.connect(output_path(database))
    try:
        with connection:
            connection.execute('CREATE TABLE IF NOT EXISTS books (id INTEGER PRIMARY KEY, title TEXT NOT NULL, author TEXT NOT NULL, publication_year INTEGER NOT NULL, UNIQUE(title, author, publication_year))')
            connection.executemany('INSERT INTO books(title, author, publication_year) VALUES (?, ?, ?) ON CONFLICT(title, author, publication_year) DO NOTHING', rows)
        for title, author, year in connection.execute('SELECT title, author, publication_year FROM books ORDER BY title'):
            print(f'{title} | {author} | {year}')
        print(f'Processed {len(rows)} books; skipped {skipped} incomplete records.')
    finally:
        connection.close()
if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--url', default=DEFAULT_URL)
    parser.add_argument('--source', choices=['standard', 'openlibrary'], default='openlibrary')
    parser.add_argument('--database', default='assignment1/output/books.db')
    args = parser.parse_args()
    try:
        run(args.url, args.database, args.source)
    except (ValueError, OSError, sqlite3.Error) as exc:
        parser.exit(1, f'Error: {exc}\n')
