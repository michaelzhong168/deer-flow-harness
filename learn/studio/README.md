# 基于 LangGraph 与 LangChain 开发 AI 自媒体内容工作室

[八节课](https://michaelzhong168.github.io/deer-flow-harness/learn/) · [参考架构 DeerFlow](https://github.com/bytedance/deer-flow)

在 Python 3.12 下运行，不用安装 DeerFlow。两个 LangChain Agent 各自通过 read_brief 工具读取本次选题。LangGraph 负责并行调度、合稿、审稿暂停与恢复。默认用本地模型替身和模板演练，两份简报都是虚构素材。

## 本地运行

解压后在 studio 目录中运行。以下为 macOS / Linux 命令，Windows 可用 `py -3.12 -m venv .venv` 和 PowerShell 的 `.venv\Scripts\Activate.ps1` 完成前两步。

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest -v
python studio.py start
python studio.py start launch.json
```

每次 start 生成新的任务 ID，打印待审目录与可直接复制的命令。保留 runs/studio.sqlite 和整个任务目录，后续命令在同一目录中执行。一次只让一名编辑操作同一任务。

1. 用 `python studio.py status 任务ID` 查询。打开待审目录，对照 input.json、draft.json、article.md、post.md、script.md 和 cover.html 核查。脚本时长为排版预估。
2. 如需改稿，复制当前 draft.json 为工作目录下的 edited.json，修改副本，运行 `python studio.py revise 任务ID edited.json`。新版本重新等待审稿，不重新生成两份稿件。原件要保留。
3. 阅读新版本后，运行 `python studio.py approve 任务ID 确认码`。检查点、文件摘要和确认码一致才会归档。ZIP 内的待审标记保留原样，REVIEW.txt 记录复核。此项目不发布内容，也不做身份认证。只在本机使用可信数据库和素材。

## 可选的模型实验

在本地环境设置 STUDIO_BASE_URL、STUDIO_MODEL、STUDIO_API_KEY，指向你有权使用且支持工具调用和普通文本 JSON 输出的 OpenAI 兼容聊天服务。然后运行 `python studio.py start launch.json --live`。这会把简报发送给该服务，可能计费。不要使用未获授权的素材或提交密钥。默认模式无须这些变量。模型若漏调工具、交错字段或改动原句，程序会停止。修正配置或素材后重新 start。

## 阅读顺序

- desk.py 负责把原始记录变成可核对的证据、校验稿件和渲染。
- agents.py 负责工具、两类模型与两个角色的交稿格式。
- workflow.py 定义所有节点和边，studio.py 使用 SQLite 保存进度并处理命令。
- review.py 管理待审文件、摘要与归档。test_desk.py 和 test_studio.py 覆盖离线运行与跨进程审稿。
