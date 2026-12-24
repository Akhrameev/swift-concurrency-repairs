"""Ensure illustrative coverage requires headings, including every nested subcase."""
import unittest
from illustrative_checks import missing_illustrative_sections

class IllustrativeChecksTests(unittest.TestCase):
    def content(self, *blocks):
        return {'pages': [{'blocks': list(blocks)}]}

    def heading(self, identifier):
        return {'type': 'paragraph', 'style': 'h2', 'text': identifier + '. Example'}

    def test_prose_reference_does_not_satisfy_section(self):
        content = self.content({'type': 'paragraph', 'style': 'body', 'text': 'I04. Mention only'})
        self.assertEqual(missing_illustrative_sections(content, [{'id': 'I04'}]), ['I04'])

    def test_every_nested_subcase_requires_its_own_heading(self):
        cases = [{'id': 'I03', 'subcases': [{'id': 'I03a'}, {'id': 'I03b'}]}, {'id': 'I04'}]
        content = self.content(self.heading('I03a'), self.heading('I04'))
        self.assertEqual(missing_illustrative_sections(content, cases), ['I03b'])
        content['pages'][0]['blocks'].append(self.heading('I03b'))
        self.assertEqual(missing_illustrative_sections(content, cases), [])
