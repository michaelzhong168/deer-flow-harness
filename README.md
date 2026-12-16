# 基于 LangGraph 与 LangChain 开发 AI 自媒体内容工作室

[在线学习](https://michaelzhong168.github.io/deer-flow-harness/learn/) · [预览样稿](https://michaelzhong168.github.io/deer-flow-harness/learn/#sample) · [下载项目](https://michaelzhong168.github.io/deer-flow-harness/learn/studio.zip) · [运行说明](learn/studio/README.md)

参考 [DeerFlow](https://github.com/bytedance/deer-flow) 的任务分工，使用 Python 3.12、LangChain 和 LangGraph 实现。无需安装 DeerFlow。

七个 LangChain Agent 在 LangGraph 中协作。从一句选题需求开始，研究公开线索、拟定大纲，并行准备长文、分镜和设计方案，生成公众号、小红书、抖音与 B站素材。复核后由编辑决定退修或本地归档。

- [AI 编辑部](learn/examples/news.zip)、[产品试用](learn/examples/launch.zip)、[社区换书](learn/examples/books.zip) 均为虚构演练，各包含 22 个待审文件。
- 默认模板模式无需模型密钥。可分别开启公开检索、外部文本模型与图像服务。标题和讨论数据只用于选题，原文须人工核实。
- 交付物包括口播稿、分镜、SRT、三种尺寸 PNG 与发布文案。项目不录制视频，不自动发布。

## 十二章实战

- [01 · 用 LangGraph 搭建七个 Agent 的编辑部，一句需求如何变成整套发布素材？](learn/01-start.html)
- [02 · Research Agent 怎么选热点？用 Hacker News、RSS 和时间衰减给候选排序](learn/02-brief.html)
- [03 · LangChain Agent Loop 如何读取证据？从 @tool 到 Planner 的四节大纲](learn/03-skill.html)
- [04 · LangGraph StateGraph 如何并行分稿？等作者、导演和设计师全部交稿再汇合](learn/04-delegate.html)
- [05 · Writer Agent 怎样写出有证据的长文？从四节大纲到公众号和短帖](learn/05-checks.html)
- [06 · Video Agent 怎样把选题拍成短视频？用六段分镜生成口播稿和 SRT 字幕](learn/06-artifacts.html)
- [07 · Designer Agent 怎么做中文封面？让图像模型画插图，用 Pillow 排三种尺寸](learn/07-quality.html)
- [08 · Publisher Agent 如何做一稿多发？把同一选题写成公众号、小红书、抖音和 B站素材](learn/08-model.html)
- [09 · Reviewer Agent 如何验稿？让 Python 查错引和数字，让编辑判断语义](learn/09-review.html)
- [10 · LangGraph Checkpoint 怎么跨进程恢复？用 SQLite 和 thread_id 找回昨天的待审稿](learn/10-checkpoint.html)
- [11 · LangGraph interrupt 怎样接住人工退修？用 Command 和 SHA-256 锁定发布版本](learn/11-approve.html)
- [12 · 接入真实大模型后怎样评测七个 Agent？分开验证检索、Tool Calling 和图像生成](learn/12-live.html)

## 维护网页

在 authoring/studio.txt 修改课程，在 learn/studio 修改示例项目。若样稿变更，先在装好依赖的 Python 3.12 环境中运行 `python authoring/samples.py`。然后运行 `python authoring/build.py` 更新网页、搜索和项目包。脚本只用随包样本制作下载文件。
