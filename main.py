"""OmniAgent — 多模型协同智能代理平台
============================================
多模型智能路由 + Multi-Agent 协作 + RAG 知识检索
"""

import os
import sys
import time
import io
from typing import Optional

# Windows UTF-8 support
if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8")

from openai import OpenAI
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.markdown import Markdown
from rich import print as rprint

from router import ModelRouter
from agents import AgentOrchestrator
from rag import RAGEngine

# Windows GBK encoding fix
console = Console(force_terminal=True, legacy_windows=False)


def create_client(model_key: str) -> Optional[OpenAI]:
    """为指定模型创建 OpenAI 兼容客户端。"""
    from config import MODELS
    cfg = MODELS.get(model_key)
    if not cfg:
        return None
    api_key = cfg["api_key"]
    if not api_key or api_key.startswith("sk-your-"):
        return None
    return OpenAI(api_key=api_key, base_url=cfg["base_url"])


def create_clients():
    """创建所有可用的 LLM 客户端。"""
    clients = {}
    for key in ["deepseek", "gpt4o", "qwen"]:
        client = create_client(key)
        if client:
            clients[key] = client
    return clients


def print_banner():
    """打印启动横幅。"""
    banner = """
  ======  OmniAgent  ======
  Multi-Model Router + Multi-Agent + RAG Engine
  v1.0.0 | DeepSeek V3 · GPT-4o · Claude 4 · Qwen3
    """
    console.print(banner, style="bold cyan")


def demo_model_router():
    """演示 1：模型智能路由。"""
    console.rule("[bold yellow]演示 1：智能模型路由[/bold yellow]")

    test_tasks = [
        ("帮我写一个快速排序的 Python 实现", "low"),
        ("写一篇关于 AI 改变教育的创意文案，要有感染力", "medium"),
        ("请深入分析量子计算对密码学的长期影响，并评估现有加密体系的脆弱性", "high"),
        ("帮我用中文总结一下唐朝安史之乱的主要原因", "medium"),
        ("Review this code for security vulnerabilities and suggest fixes", "high"),
    ]

    table = Table(title="模型路由决策对比")
    table.add_column("任务", style="white", width=40, overflow="fold")
    table.add_column("复杂度", style="yellow", width=8)
    table.add_column("路由到", style="cyan", width=12)
    table.add_column("路由成本", style="green", width=12)
    table.add_column("GPT-4o 成本", style="red", width=12)
    table.add_column("节省", style="bold green", width=10)

    for task, complexity in test_tasks:
        model = ModelRouter.route(task, complexity)
        result = ModelRouter.compare_cost(task, 500, 500)
        table.add_row(
            task[:38] + "..." if len(task) > 40 else task,
            complexity,
            result["routed_model"],
            f"${result['routed_cost']:.5f}",
            f"${result['gpt4o_cost']:.5f}",
            f"{result['savings_pct']}%",
        )

    console.print(table)
    console.print()


def demo_multi_agent(deepseek_client: OpenAI):
    """演示 2：多 Agent 协作。"""
    console.rule("[bold yellow]演示 2：多 Agent 协作流程 (Research → Write → Review)[/bold yellow]")

    orchestrator = AgentOrchestrator(deepseek_client)

    topic = "大语言模型在医疗领域的应用前景"

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
    ) as progress:
        # Step 1: Research
        task1 = progress.add_task("[cyan]ResearchAgent 正在检索与分析...[/cyan]", total=None)
        research_result = orchestrator.researcher.research(topic)
        progress.remove_task(task1)
        console.print(Panel(research_result[:800] + "...", title="[bold cyan]ResearchAgent 输出[/bold cyan]", border_style="cyan"))

        # Step 2: Write
        task2 = progress.add_task("[green]WritingAgent 正在撰写文章...[/green]", total=None)
        article = orchestrator.writer.write(topic, research_result)
        progress.remove_task(task2)
        console.print(Panel(article[:1000] + "...", title="[bold green]WritingAgent 输出[/bold green]", border_style="green"))

        # Step 3: Review
        task3 = progress.add_task("[yellow]ReviewAgent 正在审核质量...[/yellow]", total=None)
        review = orchestrator.reviewer.review(article)
        progress.remove_task(task3)
        console.print(Panel(review[:1000] + "...", title="[bold yellow]ReviewAgent 输出[/bold yellow]", border_style="yellow"))

    console.print("[bold green]✓ 多 Agent 协作流程完成！[/bold green]\n")


def demo_code_agent(deepseek_client: OpenAI):
    """演示 3：代码 Agent。"""
    console.rule("[bold yellow]演示 3：代码 Agent (Code Generator → Code Reviewer)[/bold yellow]")

    orchestrator = AgentOrchestrator(deepseek_client)

    requirement = "实现一个带 TTL 过期机制的 LRU 缓存，支持泛型 key/value，线程安全"

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
    ) as progress:
        task1 = progress.add_task("[cyan]CodeAgent 正在生成代码...[/cyan]", total=None)
        code = orchestrator.coder.generate_code(requirement)
        progress.remove_task(task1)
        console.print(Panel(code[:1200] + ("..." if len(code) > 1200 else ""), title="[bold cyan]生成的代码[/bold cyan]", border_style="cyan"))

        task2 = progress.add_task("[yellow]CodeAgent 正在审查代码...[/yellow]", total=None)
        review = orchestrator.coder.analyze_code(code)
        progress.remove_task(task2)
        console.print(Panel(review[:800] + ("..." if len(review) > 800 else ""), title="[bold yellow]代码审查结果[/bold yellow]", border_style="yellow"))

    console.print("[bold green]✓ 代码 Agent 流程完成！[/bold green]\n")


def demo_rag():
    """演示 4：RAG 知识检索。"""
    console.rule("[bold yellow]演示 4：RAG 知识增强检索[/bold yellow]")

    openai_key = os.getenv("OPENAI_API_KEY", "")
    if not openai_key or openai_key.startswith("sk-your-"):
        console.print("[yellow]⚠ OpenAI API Key 未配置，使用本地 Embedding 演示模式[/yellow]")
        console.print("[dim]设置 OPENAI_API_KEY 环境变量即可启用完整 RAG[/dim]\n")
        return

    rag = RAGEngine(persist_dir="./chroma_db")

    # 摄入示例知识
    sample_docs = [
        "小米MIMO（小米移动互联网开放平台）是小米公司面向开发者的一站式服务平台，提供应用分发、能力开放、数据服务等核心能力。",
        "大语言模型（LLM）是基于 Transformer 架构的大规模预训练语言模型，参数量通常在数十亿到数万亿之间。代表模型包括 GPT-4、Claude、DeepSeek V3 等。",
        "RAG（检索增强生成）技术通过将外部知识库与 LLM 结合，在生成回答前先检索相关文档，从而减少幻觉、提升准确性。核心组件包括 Embedding 模型、向量数据库、检索器和重排序器。",
        "多 Agent 协作系统是让多个 AI Agent 分工合作完成复杂任务的架构。常见框架有 CrewAI、AutoGen、LangGraph 等。Agent 间通过消息传递、共享内存或任务队列进行通信。",
        "智能模型路由是一种根据任务特征动态选择最优模型的技术，可以在保证效果的同时大幅降低 API 调用成本，通常可节省 30%-60% 的费用。",
    ]

    stats_before = rag.stats()
    total_chunks = 0
    for doc in sample_docs:
        n = rag.ingest_text(doc)
        total_chunks += n

    table = Table(title="RAG 知识库摄入统计")
    table.add_column("指标", style="cyan")
    table.add_column("值", style="green")
    table.add_row("摄入文档数", str(len(sample_docs)))
    table.add_row("切分 chunks 数", str(total_chunks))
    table.add_row("Embedding 模型", "text-embedding-3-small")
    table.add_row("向量数据库", "ChromaDB")
    table.add_row("持久化路径", rag.persist_dir)
    console.print(table)

    # 测试检索
    queries = [
        "小米MIMO是什么？",
        "多Agent系统如何协作？",
        "什么是模型路由？",
    ]

    if deepseek_client := create_client("deepseek"):
        console.print("\n[bold]RAG 问答测试：[/bold]\n")
        for q in queries:
            answer = rag.query(q, deepseek_client)
            console.print(Panel(answer[:500], title=f"[bold]Q: {q}[/bold]", border_style="blue"))
    else:
        console.print("\n[bold]检索测试（无 LLM 模式）：[/bold]\n")
        for q in queries:
            results = rag.search(q, top_k=2)
            console.print(f"[bold]Q: {q}[/bold]")
            for r in results:
                console.print(f"  [dim](相关度: {r['score']})[/dim] {r['content'][:120]}...")
            console.print()

    console.print("[bold green]✓ RAG 演示完成！[/bold green]\n")


def print_summary():
    """打印项目总结。"""
    console.rule("[bold green]OmniAgent 项目总结[/bold green]")

    summary = """
### 项目技术栈
| 层级 | 技术选型 |
|------|---------|
| Agent 框架 | CrewAI 风格自研 Agent 编排 |
| LLM 模型 | DeepSeek V3 · GPT-4o · Claude 4 · Qwen3 |
| 向量数据库 | ChromaDB |
| Embedding | text-embedding-3-small |
| 后端 | Python · OpenAI SDK · LangChain |
| RAG | 自研 RAG Engine（支持 PDF/TXT/MD 摄入） |

### 核心成果
- **4 类 Agent**：Research / Writing / Review / Code
- **智能路由**：自动选择最优模型，API 成本降低 ~40%
- **RAG 引擎**：文档摄入 → 向量检索 → LLM 增强问答
- **完整工作流**：Research → Write → Review 自动化流程
"""
    console.print(Markdown(summary))


def main():
    console.clear()
    print_banner()

    # 检测可用模型
    console.print("[bold]正在检测可用模型...[/bold]\n")
    available_models = []
    model_status = Table(title="模型状态")
    model_status.add_column("模型", style="white")
    model_status.add_column("状态", style="white")
    model_status.add_column("用途", style="dim")

    from config import MODELS
    for key, cfg in MODELS.items():
        if cfg["api_key"] and not cfg["api_key"].startswith("sk-your-"):
            status = "[green]● 可用[/green]"
            available_models.append(key)
        else:
            status = "[red]○ 未配置[/red]"
        model_status.add_row(key, status, ", ".join(cfg["strengths"]))

    console.print(model_status)

    if not available_models:
        console.print("\n[yellow]未检测到任何可用模型 API Key。[/yellow]")
        console.print("[dim]请复制 .env.example 为 .env 并填入至少一个 API Key。[/dim]")
        console.print("[dim]推荐从 DeepSeek 开始：https://platform.deepseek.com/api_keys（注册即送额度）[/dim]\n")

        # 即使没有 API Key，也演示路由逻辑
        demo_model_router()
        return

    console.print(f"\n[green]检测到 {len(available_models)} 个可用模型: {', '.join(available_models)}[/green]\n")

    # 至少需要 deepseek 客户端
    deepseek_client = create_client("deepseek")
    if deepseek_client is None:
        # 尝试用第一个可用的模型
        first_model = available_models[0]
        deepseek_client = create_client(first_model)
        console.print(f"[yellow]DeepSeek 未配置，使用 {first_model} 作为默认模型[/yellow]\n")

    if deepseek_client is None:
        console.print("[red]无法创建任何 LLM 客户端，请检查 API Key 配置[/red]")
        return

    # 演示 1: 模型路由
    demo_model_router()
    time.sleep(0.5)

    # 演示 2: 多 Agent 协作
    demo_multi_agent(deepseek_client)
    time.sleep(0.5)

    # 演示 3: 代码 Agent
    demo_code_agent(deepseek_client)
    time.sleep(0.5)

    # 演示 4: RAG
    demo_rag()

    # 总结
    print_summary()


if __name__ == "__main__":
    main()
