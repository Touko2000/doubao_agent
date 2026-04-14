from agent import VolcAgent
from tools import TOOLS
from config import API_KEY, MODEL, MAX_MEMORY_TURNS, MAX_STEPS, STREAM_OUTPUT


def _safe_run():
    if not API_KEY:
        raise ValueError("未读取到 ARK_API_KEY，请先在 .env 中配置。")

    agent = VolcAgent(
        api_key=API_KEY,
        tools=TOOLS,
        model=MODEL,
        max_memory_turns=MAX_MEMORY_TURNS,
    )

    print("=== 火山方舟 v3 智能 Agent ===")
    print(
        f"[CONFIG] model={MODEL}, max_memory_turns={MAX_MEMORY_TURNS}, "
        f"max_steps={MAX_STEPS}, stream={STREAM_OUTPUT}"
    )
    while True:
        user = input("\n你：").strip()
        if user in ["exit", "quit"]:
            print("会话结束。")
            break
        if not user:
            print("请输入有效问题。")
            continue

        print("\nAgent：", end="")
        ans = agent.run(user, stream=STREAM_OUTPUT, max_steps=MAX_STEPS)
        if ans:
            print(ans)


if __name__ == "__main__":
    try:
        _safe_run()
    except KeyboardInterrupt:
        print("\n已中断，程序退出。")
    except Exception as exc:
        print(f"\n启动失败：{exc}")
