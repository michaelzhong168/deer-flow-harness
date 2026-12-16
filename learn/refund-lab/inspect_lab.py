from app import client

bot = client()
print("models", [m["name"] for m in bot.list_models()["models"]])
print("skills", [s["name"] for s in bot.list_skills(enabled_only=True)["skills"]])
print(bot.chat("/refund-report 请查询门店退款率"))
