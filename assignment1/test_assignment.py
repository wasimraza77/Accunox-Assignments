import contextlib
import functools
import http.server
import io
import json
from pathlib import Path
import sqlite3
import tempfile
import threading
import unittest

import books
import import_users
import scores


class AssignmentTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(self.root))
        self.server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), handler)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.url = f'http://127.0.0.1:{self.server.server_port}/data.json'

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join()
        self.temp.cleanup()

    def serve(self, data):
        (self.root / 'data.json').write_text(json.dumps(data), encoding='utf-8')

    def test_books_http_storage_and_repeat(self):
        self.serve({'docs': [{'title': "Reader's book", 'author_name': ['A', 'B'], 'first_publish_year': 2020}, {'title': 'Incomplete'}]})
        database = self.root / 'books.db'
        books.run(self.url, database, 'openlibrary')
        books.run(self.url, database, 'openlibrary')
        with contextlib.closing(sqlite3.connect(database)) as connection:
            self.assertEqual(connection.execute('SELECT title, author, publication_year FROM books').fetchall(), [("Reader's book", 'A, B', 2020)])

    def test_scores_average_and_chart(self):
        self.serve([{'name': 'A', 'score': 85}, {'name': 'B', 'score': 72}, {'name': 'C', 'score': 93}, {'name': 'D', 'score': 70}])
        chart = self.root / 'scores.png'
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            scores.run(self.url, chart)
        self.assertIn('Average score: 80.00', output.getvalue())
        self.assertEqual(chart.read_bytes()[:8], b'\x89PNG\r\n\x1a\n')

    def test_invalid_scores(self):
        for data in ([], [{'name': 'A', 'score': True}], [{'name': 'A', 'score': 101}], {'unexpected': []}):
            self.serve(data)
            with self.assertRaises(ValueError):
                scores.run(self.url, self.root / 'invalid.png')
        self.assertFalse((self.root / 'invalid.png').exists())

    def test_users_update_and_invalid_batch(self):
        source = self.root / 'users.csv'
        database = self.root / 'users.db'
        source.write_text('name,email\nFirst,a@example.com\nUpdated,A@example.com\n', encoding='utf-8')
        import_users.run(source, database)
        import_users.run(source, database)
        source.write_text('name,email\nNew,b@example.com\nInvalid,bad\n', encoding='utf-8')
        with self.assertRaises(ValueError):
            import_users.run(source, database)
        with contextlib.closing(sqlite3.connect(database)) as connection:
            self.assertEqual(connection.execute('SELECT name,email FROM users').fetchall(), [('Updated', 'a@example.com')])


if __name__ == '__main__':
    unittest.main()
