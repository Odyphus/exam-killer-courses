"""Publish the shared course directory and the separate exercise lookup for the coach."""
from argparse import ArgumentParser
from collections import defaultdict
from pathlib import Path
import json
import re

ROOT = Path(__file__).resolve().parent
URL = "https://github.com/Odyphus/exam-killer-courses"
SITE = "https://odyphus.github.io/exam-killer/"
SAMPLES = {"运筹学": ("or", 150), "大学物理": ("ph", 294), "数据结构与算法": ("ds", 160)}
FIELDS = {"course", "use", "topic", "author", "url", "duration", "when", "practice"}


def distinct(pairs):
    result = {}
    for k, v in pairs:
        if k in result:
            raise ValueError(f"字段重复 {k}")
        result[k] = v
    return result


def plain(s, key, label):
    if not isinstance(s, str) or not s.strip() or s != s.strip() or len(s) > 120:
        raise ValueError(label + " 请检查 " + key)
    if re.search(r"[\x00-\x1f\x7f<>|\[\]\x60\\\u202a-\u202e\u2066-\u2069]", s):
        raise ValueError(label + " 请用单行纯文本")
    if key != "url" and re.search(r"://|www\.|@|(?:^|\s)\d{8,}", s, re.I):
        raise ValueError(label + " 正文请勿加入链接或联系方式")


def validate_lessons(rows):
    if not isinstance(rows, list):
        raise ValueError("练习索引应为数组")
    seen = set()
    for i, row in enumerate(rows, 1):
        label = f"第 {i} 条"
        if not isinstance(row, dict) or not FIELDS <= set(row) <= FIELDS | {"question"}:
            raise ValueError(label + " 请按 lessons.json 的字段填写")
        for key in FIELDS:
            s = row[key]
            plain(s, key, label)
        if row["use"] not in ("先看", "例题", "速查"):
            raise ValueError(label + " 请选先看、例题或速查")
        if not re.fullmatch(r"https://www\.bilibili\.com/video/BV[A-Za-z0-9]{10}/(?:\?p=[1-9][0-9]{0,3})?", row["url"]):
            raise ValueError(label + " 请用公开 BV 原链接，只保留可选的分集参数 p")
        key = row["url"].removesuffix("?p=1")
        if key in seen:
            raise ValueError(label + " 同一分集已收录，请合并建议")
        seen.add(key)
        if not re.fullmatch(r"(?:[1-9][0-9]*|0):[0-5][0-9]", row["duration"]) or row["duration"] == "0:00":
            raise ValueError(label + " 请填该节时长，单位为分和秒")
        if "question" in row:
            n = row["question"]
            if type(n) != int or not 1 <= n <= SAMPLES.get(row["course"], ("", 0))[1]:
                raise ValueError(label + " 样例题号需要对应课程的真实题目，没有样例就省略 question")


def validate(subjects):
    if not isinstance(subjects, list) or not subjects:
        raise ValueError("请至少给一个学科")
    seen, names = set(), set()
    for i, subject in enumerate(subjects, 1):
        label = f"第 {i} 个主题"
        if not isinstance(subject, dict) or set(subject) != {"category", "course", "guide", "resources"}:
            raise ValueError(label + " 需要分类、科目、选课建议和资源")
        for key in ("category", "course", "guide"):
            plain(subject[key], key, label)
        name = subject["course"]
        if name in names or name in {"参与分享", "练习索引"}:
            raise ValueError(label + " 科目重复，请合并推荐")
        names.add(name)
        if not isinstance(subject["resources"], list) or not subject["resources"]:
            raise ValueError(name + " 缺少资源")
        for item in subject["resources"]:
            if not isinstance(item, dict) or set(item) != {"title", "author", "format", "url", "why"}:
                raise ValueError(name + " 请补全标题、作者、形式、原链接和推荐理由")
            for key, value in item.items():
                plain(value, key, name)
            if any(" · " in item[k] for k in ("title", "author", "format")):
                raise ValueError(name + " 请勿在标题、作者或形式中使用列分隔符")
            url = item["url"]
            if not (re.fullmatch(r"https://www\.bilibili\.com/video/BV[A-Za-z0-9]{10}/",url)
                    or url == "https://www.hello-algo.com/"):
                raise ValueError(name + " 请用课程原页或已核验的教材主页，不带分集、时间点和分享参数")
            if url in seen:
                raise ValueError(name + " 同一份资源只需推荐一次")
            seen.add(url)


def render(subjects, lessons=None):
    """Public README has only whole resources. The skill also gets a lookup by exercise."""
    validate(subjects)
    groups = defaultdict(list)
    for subject in subjects:
        groups[subject['category']].append(subject)
    total = sum(len(s["resources"]) for s in subjects)
    lines = [
        "# Exam Killer · 共享资源库", "",
        "[Exam Killer · 考试终结者](https://github.com/Odyphus/exam-killer) 的课程和教材分享区。选一门课，看看哪份资源适合你。点标题直达原课或在线教材。", "",
        f"**{len(groups)} 类 · {len(subjects)} 个主题 · {total} 份资源**　[纠错]({URL}/issues/new?template=fix.yml)", "",
        f"**有哪门课帮你听懂了一个难点？** 共享资源库刚起步，收录的课程还很少。欢迎[提 Issue 推荐课程]({URL}/issues/new?template=recommend.yml)，也可以[直接提交 PR]({URL}/blob/main/CONTRIBUTING.md)。附上科目、原课链接和一两句推荐理由就好。新学科也欢迎。", "",
    ]
    for category, entries in groups.items():
        links = "　·　".join("[{0}](#{0})".format(s["course"]) for s in entries)
        lines.append(f"- **{category}**　{links}")
    lines += ["", "推荐依据是公开课程目录和教材内容，未逐讲看完。合集从第一讲打开，考试范围请对照本学期的要求。", ""]
    for category, entries in groups.items():
        lines += ["## " + category, ""]
        for subject in entries:
            lines += ["### " + subject["course"], "", subject["guide"], ""]
            for item in subject["resources"]:
                lines += [f'- [{item["title"]}]({item["url"]}) · {item["author"]} · {item["format"]}<br>', '  '+item['why']]
            lines.append("")
    lines += [
        "## 参与分享", "",
        f"- [提 Issue]({URL}/issues/new?template=recommend.yml)　填一张简短的推荐表就行。整套公开课、开放教材和图解教程都欢迎，无需整理分集。",
        f"- [提交 PR]({URL}/blob/main/CONTRIBUTING.md)　把推荐补进 `courses.json`，生成目录后一起提交。", "",
        "没有 GitHub 账号也可以复制下面这段话，发给同学。", "",
        "~~~text", "复习【科目】时，我用过【资源名称】。推荐给【适合谁】，因为【具体原因】。", "原链接【作者或发布机构的网址】", "~~~", "",
        f"发现链接失效、内容变动或访问限制，请[告诉我们]({URL}/issues/new?template=fix.yml)。", "",
        "Exam Killer 这个 Skill 还在早期阶段。使用中有想法或遇到问题，欢迎到主仓库提 Issue [给出优化建议](https://github.com/Odyphus/exam-killer/issues/new?template=suggestion.yml) 或 [反馈问题](https://github.com/Odyphus/exam-killer/issues/new?template=problem.yml)。", "",
        f"[一刷和二刷的原理]({SITE}#methods)　·　[三科练习册]({SITE}#samples)　·　[维护方式]({URL}/blob/main/CONTRIBUTING.md)　·　[返回主仓库](https://github.com/Odyphus/exam-killer)", "",
        f"本站只分享公开原链接。课程与教材归各自作者所有，仓库自写代码和说明按 [MIT]({URL}/blob/main/LICENSE) 发布。",
    ]
    if lessons is not None:
        validate_lessons(lessons)
        known = {s["course"] for s in subjects}
        by_subject = defaultdict(list)
        for row in lessons:
            if row['course'] not in known:
                raise ValueError("分集没有对应学科 "+row['course'])
            by_subject[row["course"]].append(row)
        lines += ["", "## 练习索引", "",
                  f"仅在需要定位具体题目时用。{len(by_subject)} 门课 · {len(lessons)} 个选段。时长按分集计算，题号对应公开样例。", ""]
        for name, group in by_subject.items():
            lines += ["### " + name, "", "<details>", "<summary>按知识点找配套讲解</summary>", "",
                      "| 遇到的问题 | 相关讲解 | 合上视频试一遍 |", "|---|---|---|"]
            for r in group:
                ref = r["url"].partition("?p=")[2]
                part = f" · P{ref}" if ref else ""
                item = f'[{r["topic"]}]({r["url"]})<br>{r["author"]}{part} · {r["duration"]}'
                task = r["practice"]
                if "question" in r:
                    n = r["question"]
                    code = SAMPLES[name][0]
                    task += f' [做 {n:03d} 题]({SITE}practice.html?course={code}&n={n})'
                lines.append(f'| **{r["use"]}**　{r["when"]} | {item} | {task} |')
            lines += ["", "</details>", ""]
    return "\n".join(lines).rstrip() + "\n"


if __name__ == "__main__":
    parser = ArgumentParser()
    parser.add_argument("--write", action="store_true", help="更新分享页")
    parser.add_argument("--snapshot", type=Path, help="导出技能使用的资源库和练习索引")
    args = parser.parse_args()
    def load(file):
        return json.loads((ROOT / file).read_text("utf8"), object_pairs_hook=distinct)
    data, lessons = load("courses.json"), load("lessons.json")
    rendered, snapshot = render(data), render(data, lessons)
    output = ROOT / "README.md"
    if args.write:
        output.write_text(rendered, encoding="utf8", newline="\n")
    if output.read_text("utf8") != rendered:
        raise SystemExit("资源库与数据不一致，请运行 python catalog.py --write")
    if args.snapshot:
        args.snapshot.write_text(snapshot, encoding="utf8", newline="\n")
    print(len(data), "subjects,", sum(len(s["resources"]) for s in data), "resources,",len(lessons),"practice links OK")
