import os
import tempfile
import unittest

from app import app, init_db


class LibraryAppTestCase(unittest.TestCase):
    def setUp(self):
        self.db_fd, self.db_path = tempfile.mkstemp()
        app.config['TESTING'] = True
        app.config['DATABASE'] = self.db_path
        self.client = app.test_client()
        init_db()

    def tearDown(self):
        os.close(self.db_fd)
        os.unlink(self.db_path)

    def test_homepage_loads(self):
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'My Personal Library', response.data)

    def test_add_book(self):
        response = self.client.post('/add', data={
            'title': 'Atomic Habits',
            'author': 'James Clear',
            'genre': 'Self-help',
            'year': '2018',
            'status': 'read',
            'rating': '5',
            'notes': 'Great practical book'
        }, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Atomic Habits', response.data)
        self.assertIn(b'James Clear', response.data)

    def test_search_book(self):
        self.client.post('/add', data={
            'title': 'Dune',
            'author': 'Frank Herbert',
            'genre': 'Sci-Fi',
            'year': '1965',
            'status': 'unread',
            'rating': '',
            'notes': ''
        }, follow_redirects=True)
        response = self.client.get('/?q=Dune')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Dune', response.data)
        self.assertNotIn(b'Atomic Habits', response.data)

    def test_edit_missing_book_returns_404(self):
        response = self.client.get('/edit/9999')
        self.assertEqual(response.status_code, 404)

    def test_homepage_shows_status_summary_counts(self):
        self.client.post('/add', data={
            'title': 'Dune',
            'author': 'Frank Herbert',
            'genre': 'Sci-Fi',
            'year': '1965',
            'status': 'unread',
            'rating': '',
            'notes': ''
        }, follow_redirects=True)
        self.client.post('/add', data={
            'title': 'Deep Work',
            'author': 'Cal Newport',
            'genre': 'Productivity',
            'year': '2016',
            'status': 'reading',
            'rating': '4',
            'notes': ''
        }, follow_redirects=True)
        self.client.post('/add', data={
            'title': 'Atomic Habits',
            'author': 'James Clear',
            'genre': 'Self-help',
            'year': '2018',
            'status': 'read',
            'rating': '5',
            'notes': ''
        }, follow_redirects=True)

        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Total Books', response.data)
        self.assertIn(b'Unread', response.data)
        self.assertIn(b'Reading', response.data)
        self.assertIn(b'Read', response.data)
        self.assertIn(b'>3<', response.data)
        self.assertIn(b'>1<', response.data)


if __name__ == '__main__':
    unittest.main()
