"""Multi-Agent 协作系统 — Research / Writing / Review / Code Agent + 异步流式支持。"""
import json
from typing import Any, AsyncGenerator, Dict, Optional
from openai import AsyncOpenAI


class BaseAgent:
    """Agent 基类。"""

    def __init__(self, name: str, role: str, model: str):
        self.name = name
        self.role = role
        self.model = model
        self.conversation_history: list = []

    def _build_messages(self, task: str, context: str = "") -> list:
        system_prompt = f"你是 {self.name}，角色是 {self.role}。请用中文回复。"
        messages = [{"role": "system", "content": system_prompt}]
        if context:
            messages.append({"role": "user", "content": f"上下文信息：\n{context}"})
        messages.append({"role": "user", "content": task})
        self.conversation_history = messages
        return messages

    async def athink(self, task: str, async_client: AsyncOpenAI, context: str = "",
                     temperature: float = 0.7, max_tokens: int = 2048) -> str:
        """异步调用 LLM 执行任务（非流式）。"""
        messages = self._build_messages(task, context)
        try:
            response = await async_client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
            )
            result = response.choices[0].message.content or ""
            self.conversation_history.append({"role": "assistant", "content": result})
            return result
        except Exception as e:
            return f"[{self.name} 执行出错]: {str(e)}"

    async def athink_stream(self, task: str, async_client: AsyncOpenAI, context: str = "",
                            temperature: float = 0.7, max_tokens: int = 2048) -> AsyncGenerator[str, None]:
        """异步流式调用 LLM 执行任务，逐 token yield。"""
        messages = self._build_messages(task, context)
        full_content = ""
        try:
            response = await async_client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                stream=True,
            )
            async for chunk in response:
                delta = chunk.choices[0].delta
                if delta.content:
                    token = delta.content
                    full_content += token
                    yield token
            self.conversation_history.append({"role": "assistant", "content": full_content})
        except Exception as e:
            yield f"\n[{self.name} 执行出错]: {str(e)}"


class ResearchAgent(BaseAgent):
    def __init__(self, model: str = "deepseek-chat"):
        super().__init__(
            name="ResearchAgent",
            role="信息检索与知识整合专家，擅长搜索、筛选和验证信息，能从多源数据中提取关键事实",
            model=model,
        )

    def research_task(self, topic: str, depth: str = "medium") -> str:
        return f"""请对以下主题进行系统性研究：

【研究主题】{topic}
【研究深度】{depth}

请按以下结构输出：
1. 核心概念梳理（什么是这个话题，关键术语解释）
2. 主流观点与技术路线（当前有哪些主要方案/观点）
3. 优劣对比（各方案的优势和局限性）
4. 关键数据与事实（如涉及，请列出关键数据点）
5. 进一步研究方向（值得深挖的方向建议）
"""


class WritingAgent(BaseAgent):
    def __init__(self, model: str = "deepseek-chat"):
        super().__init__(
            name="WritingAgent",
            role="专业内容创作者，擅长将复杂信息转化为清晰、有结构、可读性强的文字",
            model=model,
        )

    def write_task(self, topic: str, research_material: str, style: str = "专业") -> str:
        return f"""请基于以下研究材料，撰写一篇关于「{topic}」的文章。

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


class ReviewAgent(BaseAgent):
    def __init__(self, model: str = "deepseek-chat"):
        super().__init__(
            name="ReviewAgent",
            role="严格的内容质量审核专家，擅长发现事实错误、逻辑漏洞和表达问题",
            model=model,
        )

    def review_task(self, content: str, criteria: list = None) -> str:
        if criteria is None:
            criteria = ["事实准确性", "逻辑一致性", "结构完整性", "语言表达", "信息密度"]
        criteria_str = "、".join(criteria)
        return f"""请严格审查以下内容，从以下维度分别评分（1-10分）并给出修改建议：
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


class CodeAgent(BaseAgent):
    def __init__(self, model: str = "deepseek-chat"):
        super().__init__(
            name="CodeAgent",
            role="资深软件工程师，擅长 Python 编程、算法设计、代码审查和调试",
            model=model,
        )

    def generate_task(self, requirement: str, language: str = "python") -> str:
        return f"""请根据以下需求编写 {language} 代码：

【需求】
{requirement}

要求：
- 代码注释清晰
- 包含必要的错误处理
- 给出使用示例
- 时间复杂度说明（如涉及算法）

只输出代码和简要说明，不要输出无关内容。
"""

    def analyze_task(self, code: str) -> str:
        return f"""请分析以下代码的质量、安全性和性能：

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


class AgentOrchestrator:
    """Agent 编排器 — 协调多个 Agent 按工作流执行任务。"""

    def __init__(self, model: str = "deepseek-chat"):
        self.model = model
        self.researcher = ResearchAgent(model)
        self.writer = WritingAgent(model)
        self.reviewer = ReviewAgent(model)
        self.coder = CodeAgent(model)

    async def run_research_pipeline(self, async_client: AsyncOpenAI, topic: str,
                                     depth: str = "medium", style: str = "专业",
                                     stream_callback=None) -> Dict[str, Any]:
        """Research → Write → Review 流水线，每步完成后回调 stream_callback。"""
        steps = {}

        # Step 1: Research
        if stream_callback:
            await stream_callback("step_start", {"step": "research", "label": "ResearchAgent 正在检索与分析...", "agent": "ResearchAgent"})
        research_content = ""
        async for token in self.researcher.athink_stream(
            self.researcher.research_task(topic, depth), async_client
        ):
            research_content += token
            if stream_callback:
                await stream_callback("delta", {"step": "research", "content": token})
        steps["research"] = research_content
        if stream_callback:
            await stream_callback("step_complete", {"step": "research", "content": research_content[:300] + "..."})

        # Step 2: Write
        if stream_callback:
            await stream_callback("step_start", {"step": "writing", "label": "WritingAgent 正在撰写文章...", "agent": "WritingAgent"})
        article_content = ""
        async for token in self.writer.athink_stream(
            self.writer.write_task(topic, research_content, style), async_client
        ):
            article_content += token
            if stream_callback:
                await stream_callback("delta", {"step": "writing", "content": token})
        steps["article"] = article_content
        if stream_callback:
            await stream_callback("step_complete", {"step": "writing", "content": article_content[:300] + "..."})

        # Step 3: Review
        if stream_callback:
            await stream_callback("step_start", {"step": "review", "label": "ReviewAgent 正在审核质量...", "agent": "ReviewAgent"})
        review_content = ""
        async for token in self.reviewer.athink_stream(
            self.reviewer.review_task(article_content), async_client
        ):
            review_content += token
            if stream_callback:
                await stream_callback("delta", {"step": "review", "content": token})
        steps["review"] = review_content
        if stream_callback:
            await stream_callback("step_complete", {"step": "review", "content": review_content[:300] + "..."})
            await stream_callback("pipeline_complete", {"steps": list(steps.keys())})

        return steps

    async def run_code_pipeline(self, async_client: AsyncOpenAI, requirement: str,
                                 language: str = "python", stream_callback=None) -> Dict[str, Any]:
        """Code Gen → Code Review 流水线。"""
        steps = {}

        # Step 1: Generate code
        if stream_callback:
            await stream_callback("step_start", {"step": "code_gen", "label": "CodeAgent 正在生成代码...", "agent": "CodeAgent"})
        code_content = ""
        async for token in self.coder.athink_stream(
            self.coder.generate_task(requirement, language), async_client
        ):
            code_content += token
            if stream_callback:
                await stream_callback("delta", {"step": "code_gen", "content": token})
        steps["code"] = code_content
        if stream_callback:
            await stream_callback("step_complete", {"step": "code_gen", "content": code_content[:300] + "..."})

        # Step 2: Review code
        if stream_callback:
            await stream_callback("step_start", {"step": "code_review", "label": "CodeAgent 正在审查代码...", "agent": "CodeAgent"})
        review_content = ""
        async for token in self.coder.athink_stream(
            self.coder.analyze_task(code_content), async_client
        ):
            review_content += token
            if stream_callback:
                await stream_callback("delta", {"step": "code_review", "content": token})
        steps["code_review"] = review_content
        if stream_callback:
            await stream_callback("step_complete", {"step": "code_review", "content": review_content[:300] + "..."})
            await stream_callback("pipeline_complete", {"steps": list(steps.keys())})

        return steps
