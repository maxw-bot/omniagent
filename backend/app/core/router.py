"""Model Router — 智能模型路由层。"""
from app.config import MODELS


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
        scores = {"deepseek": 0, "gpt4o": 0, "claude": 0, "qwen": 0}
        task_lower = task.lower()

        for model, keywords in cls.TASK_PATTERNS.items():
            for kw in keywords:
                if kw.lower() in task_lower:
                    scores[model] += 1

        if complexity == "high":
            scores["claude"] += 3
            scores["gpt4o"] += 1
        elif complexity == "low":
            scores["deepseek"] += 3

        if any("一" <= ch <= "鿿" for ch in task):
            scores["qwen"] += 2
            scores["deepseek"] += 1

        best = max(scores, key=scores.get)
        if scores[best] == 0:
            return "deepseek"
        return best

    @classmethod
    def get_cost_estimate(cls, model: str, input_tokens: int, output_tokens: int) -> float:
        cfg = MODELS.get(model, MODELS["deepseek"])
        cost = (input_tokens / 1000) * cfg["cost_per_1k_input"] + \
               (output_tokens / 1000) * cfg["cost_per_1k_output"]
        return round(cost, 6)

    @classmethod
    def compare_cost(cls, task: str, input_tokens: int, output_tokens: int):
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

    @classmethod
    def get_scores(cls, task: str, complexity: str = "medium") -> dict:
        """返回所有模型的评分详情。"""
        scores = {"deepseek": 0, "gpt4o": 0, "claude": 0, "qwen": 0}
        task_lower = task.lower()
        for model, keywords in cls.TASK_PATTERNS.items():
            for kw in keywords:
                if kw.lower() in task_lower:
                    scores[model] += 1
        if complexity == "high":
            scores["claude"] += 3
            scores["gpt4o"] += 1
        elif complexity == "low":
            scores["deepseek"] += 3
        if any("一" <= ch <= "鿿" for ch in task):
            scores["qwen"] += 2
            scores["deepseek"] += 1
        return scores
