# AI 自媒体内容工作室

[十二章教程](https://michaelzhong168.github.io/deer-flow-harness/learn/) · [第一期样稿](https://michaelzhong168.github.io/deer-flow-harness/learn/examples/news.zip)

借鉴 DeerFlow 的任务分工，用 LangGraph 编排流程，七个角色通过 LangChain 调用只读工具。项目不依赖 DeerFlow。默认使用虚构线索和模板响应，实际运行图、工具、PNG 排版、字幕和文件审核。

## 快速开始

解压进入含 studio.py 的目录，安装 Python 3.12 与支持中文的字体。macOS / Linux 运行以下命令。Windows 在 PowerShell 中将前两行换成 `py -3.12 -m venv .venv` 和 `.venv\Scripts\Activate.ps1`。

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest -v
python studio.py start
```

找不到字体时，把 STUDIO_FONT 设为本机中文 .ttf 或 .ttc 的绝对路径。Linux 可使用 Noto Sans CJK。命令在同一目录运行。每次 start 新建任务，保留输出的任务 ID 和整个 runs 目录。旧版工作流的检查点不可混用，请在新目录运行新版项目。

## 三种输入

- `python studio.py start` 使用编辑部演练数据，分数、事件与示例地址均为虚构。
- `python studio.py start --brief launch.json` 指定产品试用记录，也可用 brief.json 运行社区换书案例，或者复制 newsroom.json 后替换为有权使用的真实记录。两条原句分别放在 claim 和 note，注明出处。
- `python studio.py start "调研最近一周 AI Agent 领域的热点，选择最值得传播的选题，制作一套自媒体发布素材。" --online` 搜索公开标题和讨论，按关键词、时间和互动打分。支持 `--keyword "AI Agent" --days 7` 强制指定检索词与窗口（1 至 30 天）。检索词可能发给外部服务。

在线来源为 Hacker News 搜索和讨论条目，以及 TechCrunch AI、OpenAI、Hugging Face RSS。公开检索不需要聊天密钥。窗口内至少要有两条不同链接，否则停止。查看 research.json 中的 warnings 和 checked 字段。对照两个标题不能证明新闻结论，请人工打开原文核读。可用整理好的 --brief 做第二轮深度创作。只在可信的纯文本阅读器中打开外部材料。

## 真实模型可选

配置系统环境变量，程序不会自行读取 .env。只配置需要的服务，不在命令行或项目文件粘贴密钥。以下调用可能计费。

| 开关 | 本地环境变量 | 服务要求 |
| --- | --- | --- |
| --live | STUDIO_BASE_URL、STUDIO_MODEL、STUDIO_API_KEY | OpenAI 兼容 Chat Completions，支持工具调用和普通文本 JSON 回复 |
| --art | STUDIO_IMAGE_URL、STUDIO_IMAGE_MODEL、STUDIO_IMAGE_KEY | 兼容 images.generate，支持 1024 × 1024 和 b64_json |

```sh
python studio.py start --brief newsroom.json --live
python studio.py start --brief newsroom.json --art
python studio.py start --online --live --art
```

--live 将角色所需材料发送给配置的文本服务。--art 将插图指令发送给配置的图像服务，本地排版标题。退修会沿用初次选择，重新执行审核与预览，可能再次产生费用。模型回复缺少工具回执、字段错误或改写证据时会停止，修正后新建任务。离线测试对图像接口使用模拟响应。

## 审核和归档

1. `python studio.py status 任务ID` 找回待审目录。打开 research.md、plan.json、article.md、post.md、script.md、voice.txt、subtitles.srt、covers/、publish/ 和 review.md，核实来源、授权、单位、标题和版式。字幕依据估算时长，需要按实录调整。
2. 需要修改时，把当前版本的 draft.json 复制到工作目录并命名为 edited.json。修改副本，执行 `python studio.py revise 任务ID edited.json`。正文有变化时同时检查短帖、镜头和渠道字段。v2 会重新送审。
3. 审阅最新版本后才执行 `python studio.py approve 任务ID 确认码`。命令行会打印可以直接复制的具体命令。归档 ZIP 包含核对过的文件、清单与 REVIEW.txt。不会向任何平台自动发帖。

只在可信本地环境中使用，单人操作同一任务。确认码只验证内容版本，未实现身份认证。不要将 runs 内数据库、原始材料或密钥公开。

## 源码

research.py 负责检索和打分，agents.py 定义角色与工具，workflow.py 连接图。desk.py 负责文本、分镜模板和检查，covers.py 绘图，delivery.py 生成字幕与四个平台的素材，review.py 绑定文件摘要，studio.py 管理命令和 SQLite。test_desk.py 与 test_studio.py 可离线运行。
