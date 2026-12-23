# 怎样补一节课

**直接填 [推荐表](https://github.com/Odyphus/exam-bank-courses/issues/new?template=recommend.yml) 即可。** 说清自己卡在哪、视频哪一段有帮助、关掉视频后能独立完成什么。失效、改分集、试看限制和题号错误用 [纠错表](https://github.com/Odyphus/exam-bank-courses/issues/new?template=fix.yml)。

例如，想推荐单纯形法，可以写「我知道挑最大的正检验数，却不懂为什么要比右端项。第三节用一组资源约束解释了什么时候会先耗尽。看完我能在一张新表上选出主元，并解释排除哪些行。」请附公开原链接和准确的分集或时间点。

## 如何决定收不收

1. 先核实发布者、标题、分集、时长和访问条件。只收可直接定位的公开课段，避开只有广告、答案展示或付费预告的片段。若无法检查原页，先保留在讨论里。
2. 对照对应练习，判断内容是否匹配。相同讲法优先保留定位清楚、跳步少、能帮学生独立作答的版本。不同讲法请说明各自适合谁。不能仅凭播放量、标题或收藏次数推荐。
3. 确认介绍是自己写的，没有个人信息、转载附件或分享追踪参数。平台和视频内的课程安排不决定学校的考试范围。
4. 维护者核对后合并，提交 Issue 不会自动入选。涉及其他平台时可先在 Issue 里推荐，经核对后再扩展网址校验。

## 直接提 Pull Request

在 `courses.json` 参照相似条目新增一条。一个分集对应一条，使用完整 BV 链接。时长按「分:秒」，`question` 只用于能对应公开样例的原题号，没有样例就省略。更新目录后一起提交数据和 README。

```sh
python -B catalog.py --write
python -B catalog.py
python -B -m unittest -v
```

检查只核对字段、链接格式、重复项、样例范围和生成结果。能否访问、讲解是否清楚、题号与内容是否匹配，仍需实际打开核对。技能发版时可用 `python -B catalog.py --snapshot ../exam-bank-skill/skills/exam-bank/references/courses.md` 更新随包索引。随后在技能仓库运行 `python -B tools/study_assets.py --write` 和 `python -B tools/study_assets.py`，确认选课页和试做页的配套练习同步。
