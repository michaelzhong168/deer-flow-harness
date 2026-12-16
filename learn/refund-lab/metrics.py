"""一行一个订单。只统计已付款订单，退款单也曾付款。"""
import csv
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

DATA = Path(__file__).with_name("orders.csv")


def calculate(path=DATA, channel="all"):
    if channel not in {"all", "web", "store"}:
        raise ValueError("未知渠道")
    seen = set()
    paid = refunded = 0
    with Path(path).open(encoding="utf-8-sig", newline="") as f:
        rows = csv.DictReader(f)
        if rows.fieldnames != ["order_id", "channel", "status"]:
            raise ValueError("表头应为 order_id,channel,status")
        for row in rows:
            if None in row or not all(v and v.strip() for v in row.values()):
                raise ValueError(f"第 {rows.line_num} 行缺少字段或多列")
            oid, source, status = (v.strip() for v in row.values())
            if oid in seen:
                raise ValueError(f"第 {rows.line_num} 行订单号重复")
            seen.add(oid)
            if source not in {"web", "store"} or status not in {"paid", "refunded", "unpaid"}:
                raise ValueError(f"第 {rows.line_num} 行渠道或状态无效")
            if channel != "all" and channel != source:
                continue
            if status != "unpaid":
                paid += 1
                refunded += int(status == "refunded")

    rate = None
    if paid:
        percent = (Decimal(100 * refunded) / paid).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP)
        rate = f"{percent}%"
    return dict(channel=channel, paid=paid, refunded=refunded, rate=rate)


if __name__ == "__main__":
    for scope in ("all", "web", "store"):
        print(calculate(channel=scope))
