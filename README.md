# 基于 LangGraph 与 LangChain 开发 AI 自媒体内容工作室

[在线学习](https://michaelzhong168.github.io/deer-flow-harness/learn/) · [预览样稿](https://michaelzhong168.github.io/deer-flow-harness/learn/#sample) · [下载项目](https://michaelzhong168.github.io/deer-flow-harness/learn/studio.zip) · [运行说明](learn/studio/README.md)

参考 [DeerFlow](https://github.com/bytedance/deer-flow) 的任务分工，使用 Python 3.12、LangChain 和 LangGraph 实现。无需安装 DeerFlow。

两位 Agent 通过工具读取同一份简报，并行写出长文、短帖和三镜头脚本。程序核对来源、生成封面，随后暂停等待人工审稿。SQLite 保存进度，退修或批准后可以继续。默认用模板模拟模型回答，实际执行工作流和工具。两个案例均为虚构，交付包仅在本地归档。

## 八节课

- [01 · 用 LangGraph 搭建 AI 内容工作室，一份选题怎样同时写成长文、短帖和分镜？](learn/01-start.html)
- [02 · LangChain Agent 读什么？把采访笔记和清点表变成可引用的 Brief](learn/02-brief.html)
- [03 · LangChain Agent Loop 怎么跑？用 @tool 和 create_agent 让作者先查证再写稿](learn/03-skill.html)
- [04 · LangGraph StateGraph 如何并行分稿？让图文作者和分镜导演互不覆盖](learn/04-delegate.html)
- [05 · LangGraph 的 combine 节点如何验稿？用 Python 拦下错引、错数和缺失分镜](learn/05-checks.html)
- [06 · LangGraph Checkpoint 怎么保存进度？用 SQLite 和 thread_id 找回昨天的待审稿](learn/06-artifacts.html)
- [07 · LangGraph interrupt 如何暂停审稿？用 Command 恢复、退修并锁定交付版本](learn/07-quality.html)
- [08 · LangChain 接入真实模型后，怎样评测自媒体 Agent 的交稿质量？](learn/08-model.html)

## 维护网页

在 authoring/studio.txt 修改课程正文，在 learn/studio 修改示例项目。用 Python 3.12 在仓库根目录运行 `python3 authoring/build.py` 重新生成课程、搜索和下载包。样稿预览从 authoring/samples.json 读取。
