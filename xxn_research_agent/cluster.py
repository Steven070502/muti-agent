import threading
from llm import LLM
from leader_agent import LeaderAgent
from work_assign import AssignAgent
from agent import Agent


class AgentCluster:
    """
    三层架构：
    1. LeaderAgent - 战略层：分析问题，给出总体方向
    2. AssignAgent - 战术层：拆解具体子任务
    3. Agent - 执行层：执行任务，输出结果
    """
    
    def __init__(self, llm: LLM):
        self.llm = llm
        self.leader = LeaderAgent(
            llm=llm,
            role="战略分析师",
            main_idea="分析核心问题，给出3-5个方向，禁止废话"
        )
        self.assign = AssignAgent(llm)

    def run(self, issue: str) -> dict:
        print(f"\n{'='*60}")
        print(f"问题：{issue[:80]}{'...' if len(issue) > 80 else ''}")
        print(f"{'='*60}")
        
        # 第一层：Leader 给总方向
        print("\n[1/3] 战略分析...")
        direction = self.leader.direct(issue)
        
        analysis = direction.get("analysis", "")
        directions = direction.get("directions", [])
        
        if not analysis or analysis == "无":
            print("分析失败，使用默认方向")
            analysis = "需要进一步分析"
            directions = ["搜索相关信息", "整理关键数据", "给出结论建议"]
        
        print(f"核心：{analysis}")
        print(f"方向：{', '.join(directions[:3])}")

        # 第二层：Assign 拆解子任务
        print("\n[2/3] 任务拆解...")
        
        direction_text = f"核心分析：{analysis}\n方向：" + "; ".join(directions)
        subtasks = self.assign.assign(direction_text)
        
        if not subtasks:
            print("拆解失败，使用默认任务")
            subtasks = [f"分析：{d}" for d in directions[:3]]
        
        print(f"任务数：{len(subtasks)}")
        for i, task in enumerate(subtasks, 1):
            print(f"  {i}. {task[:50]}{'...' if len(task) > 50 else ''}")

        # 第三层：并行执行子任务
        print(f"\n[3/3] 执行任务...")
        results = [None] * len(subtasks)
        lock = threading.Lock()

        def call_agent(idx, task):
            try:
                # 添加上下文，让Agent知道整体背景
                context_task = f"【子任务背景】整体问题分析：{analysis}\n【你的任务】{task}\n要求：直接执行，给出结果，禁止废话。"
                
                worker = Agent(self.llm)
                result = worker.run(context_task)
                
                with lock:
                    results[idx] = {"task": task, "result": result}
                print(f"  [{idx+1}/{len(subtasks)}] 完成")
            except Exception as e:
                with lock:
                    results[idx] = {"task": task, "result": f"失败: {str(e)[:50]}"}
                print(f"  [{idx+1}/{len(subtasks)}] 失败: {str(e)[:50]}")

        threads = [
            threading.Thread(target=call_agent, args=(i, task))
            for i, task in enumerate(subtasks)
        ]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        print(f"\n{'='*60}")
        print("执行结果")
        print(f"{'='*60}")
        
        has_valid_result = False
        for i, r in enumerate(results, 1):
            if r is None:
                continue
            result_text = str(r['result'])
            
            if self._is_useless_result(result_text):
                continue
            has_valid_result = True
            print(f"\n【{i}】{r['task'][:40]}")
            if len(result_text) > 300:
                print(f"{result_text[:300]}...")
            else:
                print(result_text)
        
        if not has_valid_result:
            print("\n[警告] 所有子任务均未返回有效结果。")
            print("可能原因：1) 任务拆解不当 2) 工具执行失败 3) 模型输出格式错误")

        return {"direction": direction, "results": results}
    
    def _is_useless_result(self, text: str) -> bool:
        """判断结果是否无价值"""
        useless_patterns = [
            "无法获取", "需用户授权", "超过最大步数", "执行失败",
            "expected string", "任务执行超过", "None", "null",
            "没有相关信息", "未找到", "错误：", "失败："
        ]
        text_lower = text.lower()
        return any(p.lower() in text_lower for p in useless_patterns)
