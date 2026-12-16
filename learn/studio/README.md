# AI 自媒体内容工作室 · DeerFlow v2.2.0

本应用用真实 DeerFlowClient、Skill、task、工作区和检查点组织两名作者。默认由 scripted.py 模拟模型决策，模板稿只用来验证工作流。样本为虚构。使用 macOS、Linux 或 WSL，在本目录内执行。

```sh
git clone --depth 1 --branch v2.2.0 https://github.com/bytedance/deer-flow.git ../deer-flow
uv sync --project ../deer-flow/backend --python 3.12 --frozen --no-dev
source ../deer-flow/backend/.venv/bin/activate
python studio.py
python studio.py launch.json
python -m unittest -v
```

若已有同版本环境，直接激活后执行最后三行。联网模型路径可选，复制 live.example.yaml 为 live.yaml，配置 LAB_BASE_URL、LAB_MODEL、LAB_API_KEY，运行 python studio.py --live。需要支持工具调用的兼容端点。真实服务会接收提示词和素材，可能收费，仅使用可分享内容。严格验收可能拒绝没按规则交付的模型输出。仅在可信的本机教学环境使用，LocalSandboxProvider 不提供容器隔离。

[应用教程](https://michaelzhong168.github.io/deer-flow-harness/learn/)

## 复核与归档

将下方的 D 换成程序打印的待审目录。初稿需由人核对来源、数字、推断与表达。检查器只核对字段、原句标记和部分数字，无法验证语义真伪。

1. 运行 `python3 review.py D`，阅读三份文字稿，再打开 D 下的 cover.html。
2. 如需修改，复制 D/draft.json 为 D/edited.json，改后执行 `python3 review.py D --revise runs/v2`，再对 runs/v2 复核。原稿保留。
3. 确认后运行 `python3 review.py D --approve 确认码`。输出 reviewed-*.zip，包含简报、结构化稿、文章、短帖、口播脚本、HTML 封面排版和复核标记。稿件保留待审水印，本地归档不等于对外发布。不要直接公开含原始简报的 ZIP。确认码是内容指纹，不是身份认证。
