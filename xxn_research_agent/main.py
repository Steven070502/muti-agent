import os
from dotenv  import load_dotenv
from llm     import LLM
from cluster import AgentCluster
from input_guard import InputGuard
from agent   import Agent
from memory  import Memory

load_dotenv()

llm = LLM(
    api_key  = os.environ.get("DASHSCOPE_API_KEY"),
    base_url = "https://dashscope.aliyuncs.com/compatible-mode/v1",
    model    = "qwen-turbo",
)

cluster     = AgentCluster(llm)
input_guard = InputGuard(llm)
global_memory = Memory("你是一个智能助手，帮助用户解决各种问题。")

print("="*60)
print("智能决策 Agent 系统")
print("输入 q 退出")
print("="*60)

while True:
    print()
    issue = input("请输入你的问题：").strip()

    if not issue:
        continue

    if issue.lower() in ("q", "quit", "退出"):
        print("再见！")
        break

    # 拼历史上下文
    history = global_memory.get()
    if len(history) > 1:
        context = "\n".join(
            f"{m['role']}: {m['content'][:200]}"
            for m in history[1:]
            if m['role'] in ('user', 'assistant')
        )[-2000:]  # 只取最近2000字符防止太长
        full_input = f"【历史对话】\n{context}\n\n【当前问题】{issue}"
    else:
        full_input = issue

    # 用 full_input 判断
    check_result = input_guard.check(full_input)

    if not check_result["pass"]:
        reply = check_result["direct_response"]
        print(reply)
        global_memory.add("user", issue)
        global_memory.add("assistant", reply)
        continue

    elif check_result["level"] == "simple":
        worker = Agent(llm)
        result = worker.run(full_input)  # ← 传 full_input
        print(result)
        global_memory.add("user", issue)
        global_memory.add("assistant", result)

    else:
        cluster.run(full_input)          # ← 传 full_input
        global_memory.add("user", issue)
        global_memory.add("assistant", "集群分析完成")
