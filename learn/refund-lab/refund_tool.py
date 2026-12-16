import json
from typing import Literal
from langchain_core.tools import tool
from metrics import calculate


@tool
def refund_stats(channel: Literal["all", "web", "store"]) -> str:
    """查询示例订单的退款统计。全渠道用 all，线上用 web，门店用 store。"""
    return json.dumps(calculate(channel=channel), ensure_ascii=False)


if __name__ == "__main__":
    print(refund_stats.args)
    print(refund_stats.invoke({"channel": "web"}))
