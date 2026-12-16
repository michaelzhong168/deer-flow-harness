# DeerFlow 从 0 到 1 · 退款报告 Agent

适用 macOS、Linux 和 WSL。需要 Git、uv 和 Python 3.12。安装后使用本地脚本模型，不需要 API Key。订单均为虚构。在线教程见 [九节实战课](https://michaelzhong168.github.io/deer-flow-harness/learn/)。

## 运行

解压后在 refund-lab 目录打开终端。将官方 v2.2.0 放到相邻的 deer-flow 目录。使用独立的干净目录，避免加载其他项目的配置。

```sh
git clone --depth 1 --branch v2.2.0 https://github.com/bytedance/deer-flow.git ../deer-flow
uv sync --project ../deer-flow/backend --python 3.12 --frozen --no-dev
source ../deer-flow/backend/.venv/bin/activate
python -m unittest -v test_lab
python app.py all --trace
```

预期共 10 项测试通过。控制台能看到 CALL、RESULT 和 AI。报告写入当前项目的 report.md，每次成功运行都会覆盖这份示例报告。再次打开终端时重新执行 source 一行。

## 依次练习

- `python metrics.py` 读取 orders.csv，统计已支付订单和退款，输出 28.57%、33.33%、25.00%。
- `python refund_tool.py` 打印参数约束与 web 查询结果。
- `python inspect_lab.py` 检查模型和 Skill，用 chat() 查门店。
- `python app.py web --trace` 观察调用与返回的 ID，检查 Markdown。
- `python -m uvicorn api:api --host 127.0.0.1 --port 8010` 启动教学接口。浏览器访问 http://127.0.0.1:8010/docs 。按 Ctrl+C 停止。

## 边界

rehearsal.py 只模拟一个渠道选择决策。DeerFlow 的技能激活、工具绑定、图执行和事件均实际运行。app.py 仅接受一次配对的 refund_stats 调用。它重新调用同一个统计函数校对结果，独立的正确性依据来自测试中的手算答案。命令行和 API 使用相同逻辑，API 不写报告。

可选的模型接入只针对支持工具调用的 Chat Completions 兼容端点。复制 live.example.yaml 为 live.yaml，设置环境变量 LAB_BASE_URL、LAB_MODEL、LAB_API_KEY，再运行 `python app.py web --live --trace`。这会向你选择的服务发送请求和工具结果，可能产生费用。请只使用虚构数据，勿提交密钥。默认测试和 API 均不会启用此模式。
