"""本地协议测试替身。只模拟一个工具选择决策，不具备语言理解能力。"""
import json
from uuid import uuid4
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import AIMessage, ToolMessage, HumanMessage
from langchain_core.outputs import ChatGeneration, ChatResult


class RehearsalModel(BaseChatModel):
    model: str = "local-script"

    @property
    def _llm_type(self):
        return "refund-rehearsal"

    def bind_tools(self, tools, **kwargs):
        names = {getattr(t, "name", None) for t in tools}
        if "refund_stats" not in names:
            raise RuntimeError("模型没有绑定 refund_stats，请检查 lab.yaml")
        return self

    def _generate(self, messages, stop=None, run_manager=None, **kwargs):
        last = messages[-1]
        if isinstance(last, ToolMessage):
            data = json.loads(last.content)
            rate = data["rate"] or "不可计算"
            reply = AIMessage(content=(
                f"渠道 {data['channel']}，已支付 {data['paid']} 笔，"
                f"退款 {data['refunded']} 笔，退款率 {rate}。"
            ))
        else:
            text = str(next(m.content for m in reversed(messages)
                            if isinstance(m, HumanMessage)))
            scope = "web" if "线上" in text else "store" if "门店" in text else "all"
            reply = AIMessage(content="", tool_calls=[{
                "name": "refund_stats", "args": {"channel": scope},
                "id": "call_" + uuid4().hex,
            }])
        return ChatResult(generations=[ChatGeneration(message=reply)])
