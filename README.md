# DeerFlow 实战 · AI 自媒体内容工作室

[在线学习](https://michaelzhong168.github.io/deer-flow-harness/learn/) · [预览样稿](https://michaelzhong168.github.io/deer-flow-harness/learn/#sample) · [下载项目](https://michaelzhong168.github.io/deer-flow-harness/learn/studio.zip) · [运行说明](learn/studio/README.md)

使用 DeerFlow v2.2.0 和 Python 3.12，让图文作者和分镜导演分别处理同一份简报，再核对来源和执行回执，生成长文、短帖、口播脚本与封面排版。默认使用本地脚本模拟模型决策，真实执行 DeerFlow 的工具调用与子任务。样稿为虚构练习，项目只在本地归档。

## 八节课

- [01 · 用 DeerFlow 搭建 AI 自媒体工作室，一份选题如何产出三种稿件？](learn/01-start.html)
- [02 · 自媒体选题如何变成 Agent 能引用的证据？从采访记录到结构化 Brief](learn/02-brief.html)
- [03 · 写一份可执行的 SKILL.md，如何约束图文作者与分镜导演？](learn/03-skill.html)
- [04 · 一轮发出两个 task，如何让 DeerFlow 子 Agent 并行写稿又互不覆盖？](learn/04-delegate.html)
- [05 · task 返回成功就能交稿吗？从执行回执到 acceptance_criteria](learn/05-checks.html)
- [06 · 从 write_file 到 present_files，主编怎样拿回草稿并接着追问？](learn/06-artifacts.html)
- [07 · AI 写了不存在的数字，如何在归档之前拦住它？](learn/07-quality.html)
- [08 · 把脚本换成真实大模型，如何衡量自媒体 Agent 的创作质量？](learn/08-model.html)

## 维护网页

在 authoring/studio.txt 修改课程正文，在 learn/studio 修改示例项目。用 Python 3.12 在仓库根目录运行 `python3 authoring/build.py` 重新生成课程、搜索和下载包。样稿预览从 authoring/samples.json 读取。
