from agent import VolcAgent
from tools import TOOLS
from config import API_KEY, MODEL


agent = VolcAgent(api_key=API_KEY, tools=TOOLS, model=MODEL)

print("=== 火山方舟 v3 智能 Agent ===")
while True:
    user = input("\n你：")
    if user in ["exit", "quit"]:
        break
    print("\nAgent：", end="")
    ans = agent.run(user, stream=True)
    if ans:
        print(ans)
