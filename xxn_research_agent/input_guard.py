
import re
from llm import LLM


class InputGuard:
    def __init__(self, llm: LLM):
        self.llm = llm

    def check(self, user_input: str) -> dict:
        user_input = user_input.strip()

        # 空输入
        if not user_input or len(user_input) < 2:
            return {
                "pass":            False,
                "level":           "empty",
                "direct_response": "请输入具体的问题。"
            }

        # LLM 判断分三级
        prompt = f"""判断用户输入属于哪个级别：

LEVEL1（纯闲聊/问候，直接回复）：你好、再见、谢谢、你是谁
LEVEL2（普通问题，单个Agent处理）：查价格、搜信息、做计算、写代码、回答问题
LEVEL3（复杂决策，需要多Agent分析）：是否接单、市场策略、风险评估、多因素权衡

用户输入：{user_input}

只输出 LEVEL1、LEVEL2 或 LEVEL3，不要其他内容："""

        messages = [
            {"role": "system", "content": "你是输入分类器，只输出LEVEL1、LEVEL2或LEVEL3。"},
            {"role": "user",   "content": prompt}
        ]

        try:
            raw = self.llm.chat(messages).strip().upper()

            if "LEVEL1" in raw:
                answer = self.llm.chat([
                    {"role": "system", "content": "你是智能助手，简洁回答用户。"},
                    {"role": "user",   "content": user_input}
                ])
                print("1")
                return {
                    "pass":            False,
                    "level":           "chat",
                    "direct_response": answer
                }

            elif "LEVEL2" in raw:
                print("2")
                return {
                    "pass":  True,
                    "level": "simple",
                    "direct_response": None
                }

            else:  # LEVEL3 或无法判断
                print("3")
                return {
                    "pass":  True,
                    "level": "complex",
                    "direct_response": None
                }

        except Exception:
            return {
                "pass":  True,
                "level": "complex",
                "direct_response": None
            }