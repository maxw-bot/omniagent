"""Model Router — 智能模型路由层，根据任务特征自动选择最优模型。"""

from typing import Optional
from config import MODELS


class ModelRouter:
    """根据任务类型、复杂度、语言等特征路由到最合适的模型。"""

    TASK_PATTERNS = {
        "deepseek": [
            "代码", "debug", "bug", "编程", "写一个", "实现",
            "code", "python", "function", "algorithm",
            "简单", "查询", "翻译", "总结", "概括",
        ],
        "gpt4o": [
            "创意", "文案", "广告", "故事", "slogan",
            "creative", "story", "marketing", "brainstorm",
            "多模态", "图片", "图像",
        ],
        "claude": [
            "分析", "推理", "对比", "评估", "审查",
            "长文", "论文", "报告", "复杂",
            "analysis", "reasoning", "review", "evaluate",
            "安全", "合规", "法律",
        ],
        "qwen": [
            "中文", "古诗", "成语", "文言文", "传统文化",
            "政策", "政府", "党建",
        ],
    }

    @classmethod
    def route(cls, task: str, complexity: str = "medium") -> str:
        """
        根据任务内容和复杂度路由到最佳模型。

        Args:
            task: 任务描述文本
            complexity: 复杂度等级 (low/medium/high)

        Returns:
            模型标识符 (deepseek/gpt4o/claude/qwen)
        """
        scores = {"deepseek": 0, "gpt4o": 0, "claude": 0, "qwen": 0}
        task_lower = task.lower()

        for model, keywords in cls.TASK_PATTERNS.items():
            for kw in keywords:
                if kw.lower() in task_lower:
                    scores[model] += 1

        # 根据复杂度调整权重
        if complexity == "high":
            scores["claude"] += 3
            scores["gpt4o"] += 1
        elif complexity == "low":
            scores["deepseek"] += 3

        # 中文内容默认加分给 qwen 和 deepseek
        if any("一" <= ch <= "鿿" for ch in task):
            scores["qwen"] += 2
            scores["deepseek"] += 1

        best = max(scores, key=scores.get)
        if scores[best] == 0:
            return "deepseek"  # 默认走最省钱的
        return best

    @classmethod
    def get_cost_estimate(cls, model: str, input_tokens: int, output_tokens: int) -> float:
        """估算调用成本（美元）。"""
        cfg = MODELS.get(model, MODELS["deepseek"])
        cost = (input_tokens / 1000) * cfg["cost_per_1k_input"] + \
               (output_tokens / 1000) * cfg["cost_per_1k_output"]
        return round(cost, 6)

    @classmethod
    def compare_cost(cls, task: str, input_tokens: int, output_tokens: int):
        """对比路由模型 vs 全用 GPT-4o 的成本。"""
        routed_model = cls.route(task)
        routed_cost = cls.get_cost_estimate(routed_model, input_tokens, output_tokens)
        gpt4o_cost = cls.get_cost_estimate("gpt4o", input_tokens, output_tokens)
        savings = round((1 - routed_cost / gpt4o_cost) * 100, 1) if gpt4o_cost > 0 else 0
        return {
            "routed_model": routed_model,
            "routed_cost": routed_cost,
            "gpt4o_cost": gpt4o_cost,
            "savings_pct": savings,
        }
