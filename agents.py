"""Multi-Agent 协作系统 — Research / Writing / Review / Code 四个 Agent。"""

import json
from typing import Any, Dict, Optional
from openai import OpenAI


class BaseAgent:
    """Agent 基类。"""

    def __init__(self, name: str, role: str, model: str, client: OpenAI):
        self.name = name
        self.role = role
        self.model = model
        self.client = client
        self.conversation_history: list = []

    def think(self, task: str, context: str = "") -> str:
        """调用 LLM 执行任务。"""
        system_prompt = f"你是 {self.name}，角色是 {self.role}。请用中文回复。"
        messages = [{"role": "system", "content": system_prompt}]

        if context:
            messages.append({"role": "user", "content": f"上下文信息：\n{context}"})

        messages.append({"role": "user", "content": task})
        self.conversation_history = messages

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=0.7,
                max_tokens=2048,
            )
            result = response.choices[0].message.content or ""
            self.conversation_history.append({"role": "assistant", "content": result})
            return result
        except Exception as e:
            return f"[{self.name} 执行出错]: {str(e)}"


class ResearchAgent(BaseAgent):
    """研究 Agent — 信息检索、资料汇总、事实核查。"""

    def __init__(self, client: OpenAI, model: str = "deepseek-chat"):
        super().__init__(
            name="ResearchAgent",
            role="信息检索与知识整合专家，擅长搜索、筛选和验证信息，能从多源数据中提取关键事实",
            model=model,
            client=client,
        )

    def research(self, topic: str, depth: str = "medium") -> str:
        """对给定主题进行深度研究。"""
        task = f"""请对以下主题进行系统性研究：

【研究主题】{topic}
【研究深度】{depth}

请按以下结构输出：
1. 核心概念梳理（什么是这个话题，关键术语解释）
2. 主流观点与技术路线（当前有哪些主要方案/观点）
3. 优劣对比（各方案的优势和局限性）
4. 关键数据与事实（如涉及，请列出关键数据点）
5. 进一步研究方向（值得深挖的方向建议）
"""
        return self.think(task)


class WritingAgent(BaseAgent):
    """写作 Agent — 内容生成、结构化输出。"""

    def __init__(self, client: OpenAI, model: str = "deepseek-chat"):
        super().__init__(
            name="WritingAgent",
            role="专业内容创作者，擅长将复杂信息转化为清晰、有结构、可读性强的文字",
            model=model,
            client=client,
        )

    def write(self, topic: str, research_material: str, style: str = "专业") -> str:
        """基于研究材料撰写结构化内容。"""
        task = f"""请基于以下研究材料，撰写一篇关于「{topic}」的文章。

【风格要求】{style}
【字数要求】800-1500 字

【研究材料】
{research_material}

要求：
- 结构清晰，有引言、正文、结论
- 语言专业但不晦涩
- 如有数据请保留原始数据
- 结尾给出 3 个关键要点（takeaways）
"""
        return self.think(task)


class ReviewAgent(BaseAgent):
    """审查 Agent — 质量把控、事实核查、逻辑校验。"""

    def __init__(self, client: OpenAI, model: str = "deepseek-chat"):
        super().__init__(
            name="ReviewAgent",
            role="严格的内容质量审核专家，擅长发现事实错误、逻辑漏洞和表达问题",
            model=model,
            client=client,
        )

    def review(self, content: str, criteria: Optional[list] = None) -> str:
        """审查内容质量并给出评分与修改建议。"""
        if criteria is None:
            criteria = ["事实准确性", "逻辑一致性", "结构完整性", "语言表达", "信息密度"]

        criteria_str = "、".join(criteria)
        task = f"""请严格审查以下内容，从以下维度分别评分（1-10分）并给出修改建议：
{criteria_str}

【待审查内容】
{content}

输出格式：
## 各维度评分
- 事实准确性: X/10 — 说明
- 逻辑一致性: X/10 — 说明
- 结构完整性: X/10 — 说明
- 语言表达: X/10 — 说明
- 信息密度: X/10 — 说明

## 综合评分: X/10

## 主要问题
（列出 3 个最关键的问题）

## 修改建议
（给出具体可操作的修改方案）
"""
        return self.think(task)


class CodeAgent(BaseAgent):
    """代码 Agent — 代码生成、分析、调试。"""

    def __init__(self, client: OpenAI, model: str = "deepseek-chat"):
        super().__init__(
            name="CodeAgent",
            role="资深软件工程师，擅长 Python 编程、算法设计、代码审查和调试",
            model=model,
            client=client,
        )

    def generate_code(self, requirement: str, language: str = "python") -> str:
        """根据需求生成代码。"""
        task = f"""请根据以下需求编写 {language} 代码：

【需求】
{requirement}

要求：
- 代码注释清晰
- 包含必要的错误处理
- 给出使用示例
- 时间复杂度说明（如涉及算法）

只输出代码和简要说明，不要输出无关内容。
"""
        return self.think(task)

    def analyze_code(self, code: str) -> str:
        """分析代码质量、安全性和性能。"""
        task = f"""请分析以下代码的质量、安全性和性能：

```python
{code}
```

输出：
1. 代码质量评分 (1-10)
2. 潜在 Bug
3. 安全隐患
4. 性能优化建议
5. 改进后的代码（如有必要）
"""
        return self.think(task)


class AgentOrchestrator:
    """Agent 编排器 — 协调多个 Agent 按工作流执行任务。"""

    def __init__(self, deepseek_client: OpenAI, gpt4o_client: Optional[OpenAI] = None):
        self.researcher = ResearchAgent(deepseek_client)
        self.writer = WritingAgent(gpt4o_client or deepseek_client)
        self.reviewer = ReviewAgent(deepseek_client)
        self.coder = CodeAgent(deepseek_client)

    def run_research_pipeline(self, topic: str) -> Dict[str, Any]:
        """执行 Research → Write → Review 完整流程。"""
        steps = {}

        # Step 1: Research
        steps["research"] = self.researcher.research(topic)

        # Step 2: Write
        steps["article"] = self.writer.write(topic, steps["research"])

        # Step 3: Review
        steps["review"] = self.reviewer.review(steps["article"])

        return steps

    def run_code_pipeline(self, requirement: str) -> Dict[str, Any]:
        """执行 Code Generation → Code Review 流程。"""
        steps = {}

        # Step 1: Generate code
        steps["code"] = self.coder.generate_code(requirement)

        # Step 2: Review code
        steps["code_review"] = self.coder.analyze_code(steps["code"])

        return steps
