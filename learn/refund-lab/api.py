"""仅用于本机练习，默认使用脚本模型。"""
from typing import Literal
from fastapi import FastAPI
from app import client, query

api = FastAPI(title="退款率实验")


@api.get("/refunds")
def refunds(channel: Literal["all", "web", "store"] = "all"):
    return query(client(), channel)
