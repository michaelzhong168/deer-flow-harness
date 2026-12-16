"""DeerFlow v2.2.0 退款统计实验。不传 --live 时只用脚本替身。"""
import argparse
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent
os.environ["DEER_FLOW_HOME"] = str(ROOT / ".lab-state")
os.environ["DEER_FLOW_PROJECT_ROOT"] = str(ROOT)
os.environ["DEER_FLOW_CONFIG_PATH"] = str(ROOT / "lab.yaml")
from deerflow.client import DeerFlowClient
from metrics import calculate

QUESTIONS = {"web": "线上", "store": "门店", "all": "全渠道"}


def client(live=False):
    config = ROOT / ("live.yaml" if live else "lab.yaml")
    if live and not all(os.environ.get(k) for k in
                        ("LAB_MODEL", "LAB_BASE_URL", "LAB_API_KEY")):
        raise ValueError("请配置 LAB_MODEL、LAB_BASE_URL 和 LAB_API_KEY")
    os.environ["DEER_FLOW_CONFIG_PATH"] = str(config)
    return DeerFlowClient(config_path=str(config), thinking_enabled=False,
                          available_skills={"refund-report"})


def query(bot, channel, trace=False):
    prompt = f"/refund-report 请调用 refund_stats 查询{QUESTIONS[channel]}退款率"
    calls, results = {}, {}
    activated = ended = False
    for event in bot.stream(prompt):
        if event.type == "end":
            ended = True
        if event.type != "messages-tuple":
            continue
        msg = event.data
        skill = (msg.get("additional_kwargs") or {}).get("skill_usage") or {}
        if skill.get("name") == "refund-report":
            activated = True
        for call in msg.get("tool_calls") or []:
            if call["name"] == "refund_stats":
                calls[call["id"]] = call["args"]["channel"]
                if trace:
                    print("CALL", call["id"], call["args"])
        if msg["type"] == "tool" and msg.get("name") == "refund_stats":
            key = msg["tool_call_id"]
            if trace:
                print("RESULT", key, msg["content"])
            results[key] = json.loads(msg["content"])
        if trace and msg["type"] == "ai" and msg.get("content"):
            print("AI", msg["content"])
    if not (ended and activated):
        raise RuntimeError("没有收到 end 或未检测到 refund-report 技能")
    if len(calls) != 1 or calls.keys() != results.keys():
        raise RuntimeError("需要且只允许一次配对的统计调用，请检查工具事件")
    key = next(iter(calls))
    data = results[key]
    if calls[key] != channel or data != calculate(channel=channel):
        raise RuntimeError("工具渠道或统计结果不符合预期")
    return data


def markdown(data):
    rate = data["rate"] or "不可计算"
    return (f"# {QUESTIONS[data['channel']]}退款报告\n\n"
            f"已支付 {data['paid']} 笔，退款 {data['refunded']} 笔，"
            f"退款率 {rate}。\n\n"
            "口径：已支付订单含退款单，不含未付款订单。\n")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("channel", choices=QUESTIONS, nargs="?", default="all")
    parser.add_argument("--trace", action="store_true")
    parser.add_argument("--live", action="store_true")
    args = parser.parse_args()
    data = query(client(args.live), args.channel, args.trace)
    report = markdown(data)
    (ROOT / "report.md").write_text(report, encoding="utf-8")
    print(report)


if __name__ == "__main__":
    main()
