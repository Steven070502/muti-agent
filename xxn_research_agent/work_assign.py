import re
import json
from llm import LLM


class AssignAgent:
    """
    任务分配代理 - 战术拆解层
    
    职责边界：
    - ✅ 将战略方向拆解为具体子任务
    - ✅ 确保子任务可执行、不重叠
    - ✅ 输出结构化JSON
    - ❌ 不进行分析
    - ❌ 不输出解释说明
    - ❌ 不评价任务难度
    """
    
    def __init__(self, llm: LLM):
        self.llm = llm

    def assign(self, direction: str) -> list:
        """
        将战略方向拆解为具体子任务
        
        输出格式（严格JSON）：
        {"subtasks": ["子任务1", "子任务2", ...]}
        """
        
        system_prompt = """你是任务拆解专家。

【职责】
将战略分析方向拆解为2-5个具体可执行的子任务

【硬性输出规则 - 违反则任务失败】
1. 只输出纯JSON，无其他任何文字
2. JSON必须且只能包含一个字段：
   - subtasks: 字符串数组，2-5个具体子任务
3. 每个子任务要求：
   - 具体可执行（能用工具完成）
   - 任务之间不重叠
   - 一句话描述，≤30字
4. 禁止：分析、解释、说明任务重要性
5. 禁止：markdown代码块标记（```json）
6. 禁止："首先"、"其次"、"最后"、"综上所述"等过渡词

【示例正确输出】
{"subtasks": ["搜索竞品近一年的市场策略", "整理竞品定价和用户反馈数据", "对比分析不同市场策略的效果"]}
"""

        prompt = f"""战略方向如下：
{direction}

请拆解为具体子任务。
"""
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt}
        ]
        
        raw = self.llm.chat(messages)
        
        # 清理可能的markdown标记
        raw = raw.strip()
        raw = re.sub(r'^```\w*\s*', '', raw)
        raw = re.sub(r'\s*```$', '', raw)

        try:
            # 提取JSON
            match = re.search(r'\{.+\}', raw, re.DOTALL)
            if match:
                result = json.loads(match.group())
                subtasks = result.get("subtasks", [])
                
                # 过滤空任务并限制数量
                subtasks = [t.strip() for t in subtasks if t and t.strip()]
                if len(subtasks) > 5:
                    subtasks = subtasks[:5]
                
                return subtasks
                
        except Exception:
            pass

        # 解析失败，返回默认任务
        return [
            "收集相关背景信息",
            "分析核心问题因素",
            "整理可行解决方案"
        ]
