import unittest
from html.parser import HTMLParser
from pathlib import Path


class PortfolioParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_selected_work = False
        self.section_depth = 0
        self.current_project = None
        self.projects = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'section' and attrs.get('id') == 'selected-work':
            self.in_selected_work = True
            self.section_depth = 1
        elif self.in_selected_work and tag == 'section':
            self.section_depth += 1
        if self.in_selected_work and tag == 'article':
            self.current_project = {'text': '', 'links': []}
        if self.current_project is not None and tag == 'a':
            self.current_project['links'].append(attrs.get('href'))

    def handle_data(self, data):
        if self.current_project is not None:
            self.current_project['text'] += data

    def handle_endtag(self, tag):
        if self.current_project is not None and tag == 'article':
            self.projects.append(self.current_project)
            self.current_project = None
        if self.in_selected_work and tag == 'section':
            self.section_depth -= 1
            if not self.section_depth:
                self.in_selected_work = False


class PortfolioTest(unittest.TestCase):
    def test_shed_is_linked_in_selected_work_alongside_existing_projects(self):
        parser = PortfolioParser()
        parser.feed((Path(__file__).resolve().parents[1] / 'index.html').read_text())
        self.assertEqual(len(parser.projects), 3)
        self.assertTrue(any('Voluntrack' in p['text'] for p in parser.projects))
        self.assertTrue(any('GearHub' in p['text'] for p in parser.projects))
        shed = next((p for p in parser.projects if 'shed.' in p['text']), None)
        if shed is None:
            self.fail('Shed should appear in Selected work with its wordmark')
        assert shed is not None
        self.assertIn('equipment', shed['text'].lower())
        self.assertIn('https://shed-production-njowpu.laravel.cloud', shed['links'])


if __name__ == '__main__':
    unittest.main()
