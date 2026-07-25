import tempfile
import unittest
from pathlib import Path

from store import RunStore

class RunStoreTests(unittest.TestCase):
    def test_record_and_recent(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / 'runs.sqlite3'
            with RunStore(db) as store:
                first = store.record('a.md', 88, 10, 12)
                second = store.record('b.md', 72, 5, 6)
                self.assertEqual((first, second), (1, 2))
                rows = store.recent(2)
                self.assertEqual([row['source_path'] for row in rows], ['b.md', 'a.md'])
                self.assertEqual(store.total(), 2)

    def test_recent_limit_validation(self):
        with tempfile.TemporaryDirectory() as tmp:
            with RunStore(Path(tmp) / 'runs.sqlite3') as store:
                with self.assertRaises(ValueError):
                    store.recent(0)

    def test_persists_across_instances(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / 'runs.sqlite3'
            with RunStore(db) as store:
                store.record('notes.md', 60, 8, 9)
            with RunStore(db) as store:
                self.assertEqual(store.total(), 1)

if __name__ == '__main__':
    unittest.main()
