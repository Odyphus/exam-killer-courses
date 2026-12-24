"""Validate public lesson records and render the two student-facing indexes."""
from argparse import ArgumentParser
from collections import defaultdict
from pathlib import Path
import json
import re

ROOT = Path(__file__).resolve().parent
URL = "https://github.com/Odyphus/exam-bank-courses"
SITE = "https://odyphus.github.io/exam-bank-skill/"
SAMPLES = {"运筹学": ("or", 150), "大学物理": ("ph", 294), "数据结构与算法": ("ds", 160)}
FIELDS = {"course", "use", "topic", "author", "url", "duration", "when", "practice"}


def distinct(pairs):
    result = {}
    for k, v in pairs:
        if k in result:
            raise ValueError(f"字段重复 {k}")
        result[k] = v
    return result


def validate(rows):
    if not isinstance(rows, list) or not rows:
        raise ValueError("至少需要一个视频选段")
    seen = set()
    for i, row in enumerate(rows, 1):
        label = f"第 {i} 条"
        if not isinstance(row, dict) or not FIELDS <= set(row) <= FIELDS | {"question"}:
            raise ValueError(label + " 请按 courses.json 的字段填写")
        for key in FIELDS:
            s = row[key]
            if not isinstance(s, str) or not s.strip() or s != s.strip() or len(s) > 120:
                raise ValueError(label + " 请检查 " + key)
            if re.search(r"[\x00-\x1f\x7f<>|\[\]\x60\\\u202a-\u202e\u2066-\u2069]", s):
                raise ValueError(label + " 请用单行纯文本")
            if key != "url" and re.search(r"://|www\.|@|(?:^|\s)\d{8,}", s, re.I):
                raise ValueError(label + " 正文请勿加入链接或联系方式")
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


def render(rows, snapshot=False):
    validate(rows)
    groups = defaultdict(list)
    for r in rows:
        groups[r["course"]].append(r)
    lines = [
        "# 期末补课指南" + (" · 离线索引" if snapshot else ""), "",
        f"**{len(groups)} 门课 · {len(rows)} 个选段**　[按时间和卡点找课]({SITE}courses.html)　·　[推荐一节课]({URL}/issues/new?template=recommend.yml)　·　[报错或失效]({URL}/issues/new?template=fix.yml)　·　[用 Exam Bank 刷题]({SITE}#study)", "",
        "先试一道题。要是连第一步都写不出，就在下表找一个卡点，只看对应那节。关掉视频，拿张白纸做右边的练习。能自己写出第一步，就回题库继续。", "",
        f"看懂了却做不出来？可以先看 Ali Abdaal 讲[主动回忆和间隔重复]({SITE}#methods)，再回到手里的题。", "",
        "　·　".join(f"[{k}](#{k})" for k in groups), "",
        "> **先看** 适合刚接触这一章。**例题** 适合动笔时卡住。**速查** 适合学过但忘了某一步。时长按视频分集标注，P 是分集号。链接指向 UP 主原页。试做题号对应 Exam Bank 公开样例。", "",
    ]
    if snapshot:
        lines += [f"随技能附带的静态目录。[最新课程与反馈]({URL})。一次只选最贴合本题的一节。链接需要联网，题库可单独使用。", ""]
    for subject, group in groups.items():
        lines += ["## " + subject, ""]
        if subject == "数据结构与算法":
            lines += ["AcKing 的这套课分集目录到「查找」为止。想先试排序，可以从 [124 题](" + SITE + "practice.html?course=ds&n=124) 开始。", ""]
        lines += ["| 卡在哪里 | 推荐看这一节 | 合上视频试一遍 |", "|---|---|---|"]
        for r in group:
            ref = r["url"].partition("?p=")[2]
            part = f" · P{ref}" if ref else ""
            item = f'[{r["topic"]}]({r["url"]})<br>{r["author"]}{part} · {r["duration"]}'
            task = r["practice"]
            if "question" in r:
                n = r["question"]
                code = SAMPLES[subject][0]
                task += f' [做 {n:03d} 题]({SITE}practice.html?course={code}&n={n})'
            lines += [f'| **{r["use"]}**　{r["when"]} | {item} | {task} |']
        lines.append("")
    lines += [
        "## 一起补课", "",
        f"点 [推荐一节课]({URL}/issues/new?template=recommend.yml)，写清「我原来卡在哪，哪一段帮我想通了，看完能独立做什么」。有 GitHub 账号就能填，发布后内容公开。请只贴作者公开链接，去掉分享追踪参数，别贴私人笔记、收藏页或聊天截图。", "",
        f"没有 GitHub 账号，可以[复制推荐格式]({SITE}courses.html#share)发给同学。也欢迎从暂时没有选段的章节开始，比如机械波的传播方向、排序算法的稳定性。", "",
        "收录前核对原页、讲者或发布者、分集、时长和练习是否匹配。现有条目按公开目录与题型选段，未逐节听完。考试范围以本学期老师的说明为准。", "",
        f"[维护方式]({URL}/blob/main/CONTRIBUTING.md) · [题库技能](https://github.com/Odyphus/exam-bank-skill) · 本仓库自写代码与说明按 [MIT]({URL}/blob/main/LICENSE) 发布，视频由原作者提供，本仓库只做索引。",
    ]
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    parser = ArgumentParser()
    parser.add_argument("--write", action="store_true", help="重建 README")
    parser.add_argument("--snapshot", type=Path, help="导出技能内的课程索引")
    args = parser.parse_args()
    data = json.loads((ROOT / "courses.json").read_text("utf8"), object_pairs_hook=distinct)
    output = ROOT / "README.md"
    rendered = render(data)
    if args.write:
        output.write_text(rendered, encoding="utf8", newline="\n")
    if output.read_text("utf8") != rendered:
        raise SystemExit("目录与数据不一致，请运行 python catalog.py --write")
    if args.snapshot:
        args.snapshot.write_text(render(data, True), encoding="utf8", newline="\n")
    print(len(data), "lessons OK")
