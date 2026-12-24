import json
import unittest
from catalog import ROOT, render, validate, distinct


class Catalog(unittest.TestCase):
    def setUp(self):
        self.rows = json.loads((ROOT / 'courses.json').read_text('utf8'), object_pairs_hook=distinct)
        self.one = self.rows[0]

    def test_routes(self):
        html = render(self.rows)
        for row in self.rows:
            self.assertIn('](' + row['url'] + ')', html)
        self.assertIn('practice.html?course=or&n=15)', html)
        for guide in (html, render(self.rows, snapshot=True)):
            self.assertIn('https://odyphus.github.io/exam-bank-skill/#methods)', guide)
        self.assertEqual(html, (ROOT / 'README.md').read_text('utf8'))
        for name in ('recommend.yml', 'fix.yml'):
            self.assertIn('/issues/new?template=' + name, html)
            self.assertTrue((ROOT/'.github/ISSUE_TEMPLATE'/name).is_file())

    def test_duplicates(self):
        url = self.one['url'].split('?')[0]
        with self.assertRaises(ValueError):
            validate([dict(self.one, url=url), dict(self.one, url=url+'?p=1')])
        with self.assertRaises(ValueError):
            json.loads('{"name":"a","name":"b"}', object_pairs_hook=distinct)

    def test_bad_links_text_and_ids(self):
        for changes in [{'url': self.one['url']+'&vd_source=x'}, {'course':'新课'}, {'url':'https://www.bilibili.com.e.test/'},
                        {'url':'https://space.bilibili.com/12/favlist'}, {'duration':'2:60'},
                        {'question':151}, {'question':True}, {'question':0}, {'practice':'x\n### title'},
                        {'practice':'<img>'}, {'topic':'[go](x)'}, {'when':'  '}, {'secret':'no'}]:
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                validate([self.one | changes])

    def test_mobile_entry_and_form_links(self):
        for snapshot in (False, True):
            text = render([self.one], snapshot)
            for path in ('courses.html#share', 'template=recommend.yml', 'template=fix.yml'):
                self.assertIn(path, text)

    def test_new_course_requires_no_sample(self):
        row = dict(self.one, course='新课')
        row.pop('question', None)
        self.assertNotIn('practice.html?', render([row], True))
