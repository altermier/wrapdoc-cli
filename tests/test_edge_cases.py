import unittest

from wrapdoc import wrap_markdown

class EdgeCaseTests(unittest.TestCase):
    def test_empty_lines_are_preserved(self):
        wrapped = wrap_markdown('alpha\n\nbeta', 40)
        self.assertEqual(wrapped, 'alpha\n\nbeta\n')

    def test_tilde_fence_with_info_string(self):
        text = 'Intro.\n\n~~~text\nkeep this line\n~~~\n'
        wrapped = wrap_markdown(text, 20)
        self.assertIn('keep this line', wrapped)

    def test_indented_list_continuation(self):
        wrapped = wrap_markdown('1. alpha beta gamma delta epsilon', 20)
        lines = wrapped.splitlines()
        self.assertTrue(lines[1].startswith('   '))

if __name__ == '__main__':
    unittest.main()
