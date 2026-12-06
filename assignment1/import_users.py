import argparse
import csv
import sqlite3
from common import output_path, required_text
def run(source, database):
    rows = []
    with open(source, newline='', encoding='utf-8-sig') as stream:
        reader = csv.DictReader(stream)
        if not {'name', 'email'}.issubset(reader.fieldnames or []):
            raise ValueError('CSV must have name and email columns')
        for record in reader:
            name = required_text(record, 'name')
            email = required_text(record, 'email').lower()
            if email.count('@') != 1 or any(c.isspace() for c in email) or not all(email.split('@')):
                raise ValueError(f'Invalid email on CSV line {reader.line_num}')
            rows.append((name, email))
    connection = sqlite3.connect(output_path(database))
    try:
        with connection:
            connection.execute('CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT NOT NULL, email TEXT NOT NULL UNIQUE)')
            connection.executemany('INSERT INTO users(name, email) VALUES (?, ?) ON CONFLICT(email) DO UPDATE SET name=excluded.name', rows)
        count = connection.execute('SELECT COUNT(*) FROM users').fetchone()[0]
        print(f'Processed {len(rows)} CSV records; database contains {count} users.')
    finally:
        connection.close()
if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--csv', required=True)
    parser.add_argument('--database', default='assignment1/output/users.db')
    args = parser.parse_args()
    try:
        run(args.csv, args.database)
    except (ValueError, OSError, sqlite3.Error) as exc:
        parser.exit(1, f'Error: {exc}\n')
