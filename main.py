from typing import Dict

class ModelRouter:
    def __init__(self):
        self.threshold_simple = 0.3
        self.threshold_complex = 0.7

    def classify_query(self, query: str) -> float:
        """
        Simple heuristic classifier (0 → simple, 1 → complex)
        """
        length_score = min(len(query) / 200, 1)  # longer = more complex

        complex_keywords = [
            "analyze", "legal", "detailed", "architecture",
            "design", "explain in depth", "research"
        ]
        keyword_score = any(k in query.lower() for k in complex_keywords)

        return 0.5 * length_score + 0.5 * int(keyword_score)

    def route(self, query: str, available_models: Dict):
        complexity = self.classify_query(query)

        if complexity < self.threshold_simple:
            selected_model = min(available_models, key=lambda m: available_models[m]['cost_per_token'])
            reasoning = "Simple query → cheap model"
        elif complexity > self.threshold_complex:
            selected_model = max(available_models, key=lambda m: available_models[m]['quality_score'])
            reasoning = "Complex query → high-quality model"
        else:
            selected_model = sorted(
                available_models,
                key=lambda m: available_models[m]['cost_per_token'] / available_models[m]['quality_score']
            )[0]
            reasoning = "Medium complexity → balanced model"

        estimated_cost = available_models[selected_model]['cost_per_token'] * len(query.split())

        # Compare with most expensive model
        expensive_model = max(available_models, key=lambda m: available_models[m]['cost_per_token'])
        expensive_cost = available_models[expensive_model]['cost_per_token'] * len(query.split())

        savings = (expensive_cost - estimated_cost) / expensive_cost if expensive_cost else 0

        return {
            "selected_model": selected_model,
            "reasoning": reasoning,
            "estimated_cost": round(estimated_cost, 5),
            "savings_vs_expensive": round(savings * 100, 2)
        }


# ------------------ Example Usage ------------------

available_models = {
    "gpt-3.5-turbo": {"cost_per_token": 0.000001, "quality_score": 0.6},
    "gpt-4": {"cost_per_token": 0.00003, "quality_score": 0.95}
}

router = ModelRouter()

queries = [
    "What is 2+2?",
    "Write a detailed legal analysis of antitrust law in tech"
]

for q in queries:
    result = router.route(q, available_models)
    print(f"\nQuery: {q}")
    print(result)