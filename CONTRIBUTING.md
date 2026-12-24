# 给 Exam Killer 共享资源库推荐资料

**推荐课程有两种方式，选一种就行。**

- [提 Issue 推荐课程](https://github.com/Odyphus/exam-killer-courses/issues/new?template=recommend.yml)。写上科目、原课链接和一两句话推荐。整套课程、开放教材、图解教程都可以。新学科也欢迎，不用逐集列目录。
- [提交 Pull Request（PR）](#直接提交修改)。在自己的仓库副本里补上资源，更新目录后向本仓库的 `main` 分支提交修改。

> 数据结构与算法 · [Hello 算法](https://www.hello-algo.com/)
>
> 推荐给一看快排代码就分不清两个指针怎么走的同学。书里可以对照动画和代码，自己推一轮再检查。

已有资源的链接或介绍有误，请填[纠错表](https://github.com/Odyphus/exam-killer-courses/issues/new?template=fix.yml)。Skill 还在早期阶段，欢迎到主仓库[提改进建议](https://github.com/Odyphus/exam-killer/issues/new?template=suggestion.yml)或[反馈问题和错题](https://github.com/Odyphus/exam-killer/issues/new?template=problem.yml)。

## 怎样选资源

1. 先打开作者或发布机构的原页，核实标题、作者、内容范围和访问条件。合集用整套课的入口。若合集列表要求验证，可用带有完整合集目录的第一讲。去掉个人分享参数。只分享链接，不搬运内容。
2. 同一套课只列一次。先讲清适合怎样的同学，再写一个具体理由。已有同类推荐时，说明更适合什么情况。根据课程目录整理的建议不要写成亲历。
3. 仓库公开，别提交私密笔记、联系方式或个人收藏记录。维护者核对后合并。遇到新平台，先核对公开原址，再在两边的链接校验中扩展支持范围。

## 直接提交修改

先 [Fork 共享资源库](https://github.com/Odyphus/exam-killer-courses/fork)，将副本克隆到电脑。在 [courses.json](courses.json) 找到对应科目，参考已有条目在 `resources` 下补一条。新学科写好分类、科目、简短选课建议和至少一份资源。进入仓库目录运行下面三条命令。

```sh
python -B catalog.py --write
python -B catalog.py
python -B -m unittest -v
```

把 `courses.json` 和生成的 `README.md` 一起提交并推送到自己的副本，再[发起 PR](https://github.com/Odyphus/exam-killer-courses/compare)，选择自己的分支与本仓库的 `main` 比较。自动测试检查格式、重复、链接和目录一致性，内容与访问条件仍需打开原页确认。

## 维护者同步到主项目

`lessons.json` 只服务于按题号或知识点找讲解。它保留分集时长与旧题号，不会出现在共享仓库首页。分享新课程无需补充这个文件。

两个仓库放在同一目录时，在本仓库运行 `python -B catalog.py --snapshot ../exam-killer/skills/exam-killer/references/courses.md`。再到主仓库运行 `python -B tools/study_assets.py --write` 和 `python -B tools/study_assets.py`。共享目录只在 GitHub 发布。主项目同步技能内的只读索引，试做页继续按题号指向讲解。
