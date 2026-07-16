import io
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from store import RunStore
from wrapdoc import main, wrap_markdown

class WrapMarkdownTests(unittest.TestCase):
    def test_wraps_plain_paragraph(self):
        text = 'One two three four five six seven eight nine ten.'
        wrapped = wrap_markdown(text, 24)
        self.assertTrue(all(len(line) <= 24 for line in wrapped.splitlines()))

    def test_preserves_fenced_code(self):
        text = 'A short paragraph.\n\n```python\nprint(1234567890)\n```\n'
        wrapped = wrap_markdown(text, 20)
        self.assertIn('print(1234567890)', wrapped)

    def test_preserves_tilde_fence(self):
        text = 'Intro text.\n\n~~~\nkeep this line exactly as it is\n~~~\n'
        wrapped = wrap_markdown(text, 20)
        self.assertIn('keep this line exactly as it is', wrapped)

    def test_wraps_list_with_hanging_indent(self):
        text = '- alpha beta gamma delta epsilon zeta eta theta'
        wrapped = wrap_markdown(text, 24)
        lines = wrapped.splitlines()
        self.assertTrue(lines[0].startswith('- '))
        self.assertTrue(lines[1].startswith('  '))

    def test_heading_stays_on_one_line(self):
        text = '## A heading that is longer than the target width'
        wrapped = wrap_markdown(text, 20)
        self.assertEqual(wrapped.strip(), text)

    def test_rejects_small_width(self):
        with self.assertRaises(ValueError):
            wrap_markdown('text', 19)

class CliTests(unittest.TestCase):
    def test_stdout_and_history(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / 'notes.md'
            source.write_text('A paragraph that needs wrapping at a narrow width.', encoding='utf-8')
            db = Path(tmp) / 'runs.sqlite3'
            out = io.StringIO()
            with redirect_stdout(out):
                code = main([str(source), '--width', '30', '--db', str(db)])
            self.assertEqual(code, 0)
            self.assertIn('paragraph', out.getvalue())
            with RunStore(db) as store:
                self.assertEqual(store.total(), 1)

    def test_missing_file_exits_two(self):
        with tempfile.TemporaryDirectory() as tmp:
            err = io.StringIO()
            with redirect_stderr(err):
                code = main([str(Path(tmp) / 'missing.md'), '--no-store'])
            self.assertEqual(code, 2)
            self.assertIn('wrapdoc:', err.getvalue())

    def test_stats_lists_recent_runs(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / 'runs.sqlite3'
            with RunStore(db) as store:
                store.record('notes.md', 88, 10, 12)
            out = io.StringIO()
            with redirect_stdout(out):
                code = main(['--stats', '--db', str(db)])
            self.assertEqual(code, 0)
            self.assertIn('notes.md', out.getvalue())

if __name__ == '__main__':
    unittest.main()
