# 智能决策 Agent 系统

一个基于三层架构的智能决策系统，能够自动分析问题复杂度，通过多Agent协作完成复杂任务。

## 🌟 核心特性

- **智能输入分级**：自动识别用户输入类型，选择最佳处理策略
- **三层Agent架构**：战略层 → 战术层 → 执行层的协作模式
- **多Agent并行执行**：复杂任务自动拆解，多线程并行处理
- **工具链集成**：内置搜索、文件操作、代码执行等工具
- **对话记忆**：支持多轮对话上下文理解

## 🏗️ 系统架构

```
┌─────────────────────────────────────────────────────────┐
│                      用户输入                            │
└─────────────────────┬───────────────────────────────────┘
                      ▼
┌─────────────────────────────────────────────────────────┐
│  InputGuard (输入守卫)                                   │
│  ├── LEVEL1: 闲聊问候 → 直接回复                         │
│  ├── LEVEL2: 简单问题 → 单Agent处理                      │
│  └── LEVEL3: 复杂问题 → Agent集群处理                    │
└─────────────────────┬───────────────────────────────────┘
                      ▼
┌─────────────────────────────────────────────────────────┐
│              AgentCluster (Agent集群)                    │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐  │
│  │ LeaderAgent │ → │ AssignAgent │ → │    Agent    │  │
│  │   战略层     │    │   战术层     │    │   执行层     │  │
│  │ 分析问题核心 │    │ 拆解子任务   │    │ 执行任务     │  │
│  │ 给出方向    │    │             │    │ 输出结果     │  │
│  └─────────────┘    └─────────────┘    └─────────────┘  │
└─────────────────────────────────────────────────────────┘
```

## 📁 项目结构

```
.
├── main.py           # 主程序入口，交互式对话界面
├── agent.py          # 执行Agent，负责任务执行
├── leader_agent.py   # 领导Agent，战略分析层
├── work_assign.py    # 任务分配Agent，战术拆解层
├── cluster.py        # Agent集群，协调三层架构
├── input_guard.py    # 输入守卫，智能分级
├── tools.py          # 工具集合（搜索、文件、代码执行等）
├── memory.py         # 记忆模块，管理对话历史
├── llm.py            # LLM封装，调用大语言模型
├── test_system.py    # 系统测试脚本
└── .env              # 环境变量配置
```

## 🛠️ 工具清单

| 工具名 | 功能描述 |
|--------|----------|
| `search` | DuckDuckGo网络搜索 |
| `fetch_web` | 访问网页获取内容 |
| `read_file` | 读取本地文件 |
| `write_file` | 写入文件到本地 |
| `execute_python` | 执行Python代码 |
| `calculator` | 计算数学表达式 |
| `get_time` | 获取当前日期时间 |

## 🚀 快速开始

### 1. 环境准备

```bash
# 克隆项目
git clone <your-repo-url>
cd xxn_research_agent

# 安装依赖
pip install openai python-dotenv langchain-community duckduckgo-search
```

### 2. 配置API密钥

编辑 `.env` 文件，添加你的API密钥：

```env
DASHSCOPE_API_KEY=your_api_key_here
```

> 默认使用阿里云通义千问（qwen-turbo），可通过修改 `main.py` 更换其他兼容OpenAI接口的模型。

### 3. 运行系统

```bash
python main.py
```

### 4. 使用示例

```
============================================================
智能决策 Agent 系统
输入 q 退出
============================================================

请输入你的问题：分析一下新能源汽车市场
3
============================================================
问题：分析一下新能源汽车市场
============================================================

[1/3] 战略分析...
核心：新能源汽车市场竞争激烈，需从多维度分析
方向：分析市场份额, 研究用户画像, 评估技术发展, 对比竞品策略

[2/3] 任务拆解...
任务数：4
  1. 搜索新能源汽车最新市场份额数据
  2. 研究新能源车主的用户画像特征
  3. 分析电池技术和充电设施发展趋势
  4. 对比主要车企的产品策略和定价

[3/3] 执行任务...
...
```

## 💡 使用场景

| 场景类型 | 示例 | 处理方式 |
|---------|------|---------|
| 闲聊问候 | "你好"、"谢谢" | LEVEL1 直接回复 |
| 信息查询 | "今天星期几"、"搜索Python教程" | LEVEL2 单Agent处理 |
| 复杂分析 | "评估投资风险"、"制定市场策略" | LEVEL3 多Agent集群分析 |
| 文件操作 | "读取report.txt"、"生成代码文件" | 调用工具链执行 |
| 代码执行 | "计算复利"、"排序算法" | Python执行工具 |

## ⚙️ 核心模块详解

### InputGuard - 智能输入分级

```python
from input_guard import InputGuard

guard = InputGuard(llm)
result = guard.check("分析一下AI行业趋势")
# 返回: {"pass": True, "level": "complex", ...}
```

### Agent - 任务执行

```python
from agent import Agent

worker = Agent(llm, max_steps=8)
result = worker.run("搜索最新的Python版本信息")
```

### AgentCluster - 集群协作

```python
from cluster import AgentCluster

cluster = AgentCluster(llm)
results = cluster.run("复杂的多步骤分析问题")
```

## 🧪 运行测试

```bash
python test_system.py
```

## 📝 注意事项

1. **API密钥安全**：请勿将 `.env` 文件提交到Git仓库
2. **网络依赖**：搜索和网页抓取功能需要网络连接
3. **文件权限**：确保程序有读写文件的权限
4. **资源限制**：复杂任务会消耗较多API调用次数

## 🔧 自定义扩展

### 添加新工具

在 `tools.py` 中继承 `Tool` 类：

```python
class MyTool(Tool):
    name = "my_tool"
    description = "工具描述"
    
    def run(self, input: str) -> str:
        # 实现工具逻辑
        return "结果"
```

然后将工具添加到 `TOOL` 字典中。

### 切换LLM模型

修改 `main.py` 中的配置：

```python
llm = LLM(
    api_key="your_key",
    base_url="https://api.example.com/v1",
    model="gpt-4"
)
```

## 📄 许可证

MIT License

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！
