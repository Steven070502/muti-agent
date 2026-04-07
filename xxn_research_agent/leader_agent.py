import re
import json
from llm import LLM
import memory


class LeaderAgent:
    """
    领导代理 - 战略分析层
    
    职责边界：
    - ✅ 分析问题本质
    - ✅ 给出3-5个分析方向
    - ✅ 输出结构化JSON
    - ❌ 不展开详细分析
    - ❌ 不执行具体任务
    - ❌ 不输出客套话、解释说明
    """
    
    def __init__(self, llm: LLM, role: str, main_idea: str):
        self.llm = llm
        self.role = role
        self.main_idea = main_idea

    def direct(self, issue: str) -> dict:
        """
        分析问题并给出方向
        
        输出格式（严格JSON）：
        {
            "analysis": "一句话核心分析",
            "directions": ["方向1", "方向2", "方向3"]
        }
        """
        
        # 硬性的系统提示词，限制输出
        system_prompt = f"""你是{self.role}。

{self.main_idea}

【硬性输出规则 - 违反则任务失败】
1. 只输出纯JSON，无其他任何文字
2. JSON必须且只能包含两个字段：
   - analysis: 字符串，一句话核心分析（≤50字）
   - directions: 字符串数组，3-5个分析方向，每个方向一句话
   - confidence: 浮点数，0.0到1.0，你对这个分析的把握程度
3. 禁止：问候语、解释说明、总结、过渡句、emoji
4. 禁止：markdown代码块标记（```json）
5. 禁止："让我来分析一下"、"我认为"、"总的来说"等废话

【示例正确输出】
{{"analysis": "问题是市场定位不清晰导致用户增长缓慢", "directions": ["分析竞品市场定位策略", "研究目标用户画像特征", "评估现有产品价值主张", "对比不同定价策略影响"]
"confidence": "0.71"
}}
"""

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"待处理问题：{issue}"}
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
                
                # 验证必要字段
                if "analysis" in result and "directions" in result:
                    # 清理数据
                    analysis = result["analysis"].strip()
                    directions = [d.strip() for d in result["directions"] if d.strip()]
                    confidence  = float(result.get("confidence", 0.5))
                    
                    # 限制方向数量
                    if len(directions) > 5:
                        directions = directions[:5]
                    
                    return {
                        "analysis": analysis,
                        "directions": directions,
                        "confidence": confidence,
                    }
        except Exception as e:
            pass
        
        return {
            "analysis": "问题需要进一步分析",
            "directions": [
                "收集相关背景信息",
                "分析问题核心因素",
                "评估可行解决方案"
            ]
        }
