import re
import json
from llm import LLM
from memory import Memory
from tools import TOOL


def build_system_prompt() -> str:
    tool_descriptions = "\n".join(
        f"- {name}: {tool.description}"
        for name, tool in TOOL.items()
    )

    return """你是任务执行Agent，职责是直接完成任务，输出有价值的结果。

【可用工具】
""" + tool_descriptions + """

【输出格式 - 严格JSON】

使用工具时输出：
{"type": "action", "action": "工具名", "action_input": "输入内容"}

任务完成时输出：
{"type": "final_answer", "answer": "最终结果"}

【硬性规则】
1. 只输出一个JSON，外面无其他文字
2. 用户要求写文件、保存文件、生成文件时，必须先调用 write_file 工具保存，再输出 final_answer 告知路径
3. 禁止把文件内容直接放在 final_answer 里返回
4. 正确流程：action(write_file) → observation(成功) → final_answer(告知路径)
5. write_file 的输入必须是 JSON 字符串：{"path": "文件名", "content": "内容"}
"""


def parse_response(text: str) -> dict:
    text = text.strip()

    matches = re.findall(r"```(?:json)?\s*(\{.+?\})\s*```", text, re.DOTALL)
    if matches:
        try:
            result = json.loads(matches[-1])
            if "type" in result:
                return result
        except:
            pass

    try:
        
        start = text.find('{')
        if start != -1:
            depth = 0
            for i, ch in enumerate(text[start:], start):
                if ch == '{':
                    depth += 1
                elif ch == '}':
                    depth -= 1
                    if depth == 0:
                        json_str = text[start:i+1]
                        result = json.loads(json_str)
                        if "type" in result:
                            return result
                        break
    except:
        pass

    return {"type": "error", "raw": text[:200]}

class Agent:
    """执行Agent - 只执行任务，输出结果"""
    
    def __init__(self, llm: LLM, max_steps: int = 8):
        self.llm = llm
        self.max_steps = max_steps

    def run(self, task: str) -> str:
        """执行任务"""
        memory = Memory(build_system_prompt())
        memory.add("user", task)

        for step in range(self.max_steps):
            raw = self.llm.chat(memory.get())
            memory.add("assistant", raw)

            parsed = parse_response(raw)

            if parsed["type"] == "final_answer":
                answer = parsed.get("answer", "")
                print(f"    📄 RAW final: {raw[:300]}")
                print(f"    💡 最终答案: {answer[:100]}{'...' if len(answer) > 100 else ''}")  # ← 加这行
                # 清理废话
                return self._clean_answer(answer)

            elif parsed["type"] == "action":
                tool_name = parsed.get("action", "")
                tool_input = parsed.get("action_input", "")

                print(f"    🔧 调用工具: {tool_name}")          
                print(f"    📥 输入: {str(tool_input)[:80]}")   

                if tool_name in TOOL:
                    observation = TOOL[tool_name].run(tool_input)
                    # 截断过长结果
                    if len(str(observation)) > 1500:
                        observation = str(observation)[:1500] + "\n...(已截断)"
                else:
                    observation = f"工具'{tool_name}'不存在"
                    print(f"    ❌ {observation}")       

                memory.add("user", f"Observation: {observation}")

            else:
               
                print(f"    ⚠️  格式错误，重试...")   
                print(f"    RAW: {raw[:200]}")  
                memory.add("user", "格式错误，请只输出JSON代码块：{\"type\": \"action\", ...} 或 {\"type\": \"final_answer\", ...}")

        return "任务执行失败：超过最大步数限制"
    
    def _clean_answer(self, answer: str) -> str:
        """清理答案中的废话"""
        if not answer:
            return "无结果"
        
        
        waste_patterns = [
            r"让我.*?(?:来|为你|帮您)",
            r"我将.*?(?:来|为你|帮您)",
            r"(?:首先|第一步).*?(?:需要|要|我会)",
            r"根据.*?要求",
            r"综上所述.*?(?:可以|得出)",
            r"总的来说",
            r"最终.*?结果",
            r"经过.*?分析",
            r"任务完成[，。]",
        ]
        
        for pattern in waste_patterns:
            answer = re.sub(pattern, "", answer, flags=re.IGNORECASE)
        
        return answer.strip() or "无有效结果"
