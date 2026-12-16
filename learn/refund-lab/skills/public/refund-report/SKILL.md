---
name: refund-report
description: 按渠道查询已支付订单中的退款比例，生成简短的中文退款报告。
---

# 退款统计

使用 refund_stats 查询用户要求的渠道。全渠道对应 all，线上对应 web，门店对应 store。
每次只查一个渠道。不得编造金额、订单号或趋势。
直接引用工具返回的 paid、refunded、rate，不要自行平均渠道百分比。
若 rate 为 null，说明没有已支付订单，比例不可计算。
结尾注明统计口径为已支付订单（含退款单），不计未付款订单。
