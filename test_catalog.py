import json
import unittest
from catalog import ROOT, render, validate, validate_lessons, distinct


def load(name):
    return json.loads((ROOT/name).read_text('utf8'), object_pairs_hook=distinct)


class Catalog(unittest.TestCase):
    def setUp(self):
        self.subjects = load("courses.json")
        self.rows = load("lessons.json")
        self.subject = self.subjects[0]
        self.item = self.subject["resources"][0]
        self.row = self.rows[0]

    def test_shared_directory(self):
        page = render(self.subjects)
        self.assertEqual(page, (ROOT/"README.md").read_text("utf8"))
        self.assertEqual(page.count("### "), len(self.subjects))
        self.assertNotIn("?p=", page)
        self.assertNotIn("practice.html?", page)
        self.assertNotIn("courses.html", page)
        self.assertNotIn("|---", page)
        for group in self.subjects:
            self.assertIn("## "+group["category"], page)
            self.assertIn("### "+group["course"], page)
            self.assertIn(group["guide"],page)
            for item in group["resources"]:
                self.assertEqual(page.count("]("+item["url"]+")"),1)
                self.assertIn(item["why"],page)

    def test_skill_has_practice_links(self):
        skill = render(self.subjects, self.rows)
        self.assertTrue(skill.startswith(render(self.subjects)))
        for row in self.rows:
            self.assertIn("]("+row["url"]+")",skill)
        self.assertIn("practice.html?course=or&n=15)",skill)
        with self.assertRaises(ValueError):
            render(self.subjects, [dict(self.row,course="未登记的主题",question=1)])

    def test_course_contribution_needs_no_lesson(self):
        group = dict(self.subject, course="新课")
        page = render([group], [])
        self.assertIn(group["guide"], page)
        self.assertNotIn("practice.html?", page)
        self.assertNotIn("courses.html", page)
        for part in ("#methods)", "~~~text", "Odyphus/exam-killer)", "template=recommend.yml","template=fix.yml"):
            self.assertIn(part, page)
        for name in ("recommend.yml", "fix.yml"):
            self.assertTrue((ROOT/".github/ISSUE_TEMPLATE"/name).is_file())
        self.assertIn("提交 PR", page)
        self.assertIn("exam-killer-courses/blob/main/CONTRIBUTING.md", page)
        for form in ("suggestion.yml", "problem.yml"):
            self.assertIn("exam-killer/issues/new?template="+form, page)

    def test_reject_duplicate_subjects_and_resources(self):
        for change in ([self.subject, self.subject], [dict(self.subject, resources=[self.item,self.item])]):
            with self.assertRaises(ValueError):
                validate(change)
        with self.assertRaises(ValueError):
            json.loads('{"name":"a","name":"b"}',object_pairs_hook=distinct)

    def test_resources_must_be_recommended_and_canonical(self):
        for changes in [{"url":self.item["url"]+"?p=2"},{"url":self.item["url"]+"?vd_source=x"},
                        {"url":"https://www.hello-algo.com.e.test/"},{"why":"  "},{"title":"<img>"},
                        {"why":"a\\n### title"},{"author":"[go](x)"},{"extra":"unknown"}]:
            with self.subTest(changes=changes),self.assertRaises(ValueError):
                validate([dict(self.subject,resources=[self.item|changes])])
        for change in [{"guide":""},{"category":" "},{"resources":[]}]:
            with self.assertRaises(ValueError):
                validate([self.subject|change])

    def test_private_and_invalid_practice_urls(self):
        url=self.row["url"].split("?")[0]
        with self.assertRaises(ValueError):
            validate_lessons([dict(self.row,url=url),dict(self.row,url=url+"?p=1")])
        for changes in [{"url":url+"?p=0"},{"url":url+"?vd_source=x"},{"course":"新课"},{"url":"https://www.bilibili.com.e.test/"},
                        {"url":"https://space.bilibili.com/12/favlist"},{"duration":"2:60"},
                        {"question":151},{"question":True},{"question":0},{"practice":"x\\n### title"},
                        {"practice":"<img>"},{"topic":"[go](x)"},{"when":"  "},{"secret":"no"}]:
            with self.subTest(changes=changes),self.assertRaises(ValueError):
                validate_lessons([self.row|changes])
