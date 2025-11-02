import os
from datetime import datetime
from dotenv import load_dotenv
import google.generativeai as genai
import pandas as pd
from run_experiment import LLMEvaluator


load_dotenv()


class GeminiEvaluator(LLMEvaluator):
    def __init__(
        self,
        api_key: str,
        dataset_path: str,
        model: str = "models/gemini-pro-latest",
        fallback_model: str = None,
    ):
        # We intentionally do not call super().__init__ to avoid creating an OpenAI client.
        self.model = self._resolve_model_name(model)
        fallback_from_env = os.getenv("GEMINI_FALLBACK_MODEL")
        fallback_source = fallback_model or fallback_from_env or "models/gemini-flash-latest"
        resolved_fallback = self._resolve_model_name(fallback_source)
        self._fallback_model = resolved_fallback if resolved_fallback != self.model else None
        self.dataset_path = dataset_path
        self.df = None
        self.results = []
        self.last_results_path = None
        self.last_summary_path = None
        self.load_and_validate_data()
        genai.configure(api_key=api_key)
        os.makedirs("results", exist_ok=True)
        print(f"[Init] Gemini client configured for {self.model}")
        if self._fallback_model:
            print(f"[Info] Fallback model available: {self._fallback_model}")
        self._print_available_models()

    @staticmethod
    def _resolve_model_name(model: str) -> str:
        """Normalize model name so it works with the Generative AI client."""
        if model.startswith("models/"):
            return model
        if model.endswith("-latest"):
            return model
        if model in {"gemini-1.5-pro", "gemini-1.5-flash"}:
            return f"{model}-latest"
        return model

    @staticmethod
    def _model_slug(model_name: str) -> str:
        """Convert a model identifier into a filesystem-safe slug."""
        return (
            model_name.replace("models/", "")
            .replace("/", "_")
            .replace(":", "_")
        )

    @property
    def model_slug(self) -> str:
        return self._model_slug(self.model)

    @staticmethod
    def _print_available_models():
        """Log the list of models that support generateContent."""
        try:
            models = []
            fallback = None
            for m in genai.list_models():
                supported = getattr(m, "supported_generation_methods", []) or []
                if "generateContent" in supported:
                    models.append(m.name)
                    if not fallback and "flash" in m.name:
                        fallback = m.name
            if models:
                print("\n[Info] Models supporting generate_content:")
                for name in models:
                    print(f"  - {name}")
                if fallback:
                    os.environ.setdefault("GEMINI_FALLBACK_MODEL", fallback)
            else:
                print("[Warn] No models supporting generate_content were returned.")
        except Exception as exc:
            print(f"[Warn] Unable to list models: {exc}")

    def query_llm(self, question: str, context: str = "", max_retries: int = 3):
        relevant_data = self.get_relevant_data_for_question(question)
        prompt = f"""
You are a sports analytics expert analyzing NCAA Division 1 Women's Lacrosse data.

Here is the relevant dataset:
{relevant_data}

{context}

Question: {question}
"""
        for attempt in range(max_retries):
            try:
                response = genai.GenerativeModel(self.model).generate_content(prompt)
                return {
                    "response": response.text,
                    "tokens_used": 0,
                    "model": self.model,
                    "timestamp": datetime.now().isoformat(),
                    "attempt": attempt + 1,
                }
            except Exception as e:
                error_text = str(e)
                print(f"[Warn] Attempt {attempt + 1} failed: {error_text}")
                if (
                    "404" in error_text
                    and self._fallback_model
                    and self._fallback_model != self.model
                ):
                    print(
                        f"[Info] Switching model from {self.model} to "
                        f"{self._fallback_model} due to availability."
                    )
                    self.model = self._fallback_model
                    self._fallback_model = None
                    continue
                if attempt == max_retries - 1:
                    return {
                        "response": f"ERROR: {e}",
                        "tokens_used": 0,
                        "model": self.model,
                        "timestamp": datetime.now().isoformat(),
                        "attempt": attempt + 1,
                    }

    def _save_results(self, results, summary):
        """Override to ensure filenames are safe and stored in results/."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_model = self.model_slug

        results_df = pd.DataFrame(results)
        results_path = os.path.join("results", f"llm_evaluation_results_{safe_model}_{timestamp}.csv")
        results_df.to_csv(results_path, index=False)
        self.last_results_path = results_path

        summary_path = os.path.join("results", f"llm_evaluation_summary_{safe_model}_{timestamp}.txt")
        with open(summary_path, "w", encoding="utf-8") as f:
            f.write("LLM EVALUATION SUMMARY\n")
            f.write("=" * 50 + "\n")
            f.write(f"Model: {summary['model_used']}\n")
            f.write(f"Timestamp: {summary['timestamp']}\n")
            f.write(f"Overall Accuracy: {summary['overall_accuracy']:.1%}\n")
            f.write(f"Total Questions: {summary['total_questions']}\n")
            f.write(f"Total Tokens Used: {summary['total_tokens_used']:,}\n")
            f.write(f"First-Try Success Rate: {summary['first_try_success_rate']:.1%}\n")
            f.write(f"Shows Reasoning Rate: {summary['reasoning_quality_rate']:.1%}\n")
            f.write(f"Average Response Length: {summary['average_response_length']:.0f} characters\n\n")

            f.write("ACCURACY BY DIFFICULTY LEVEL\n")
            f.write("-" * 30 + "\n")
            for difficulty, stats in summary["by_difficulty"]["mean"].items():
                count = summary["by_difficulty"]["count"][difficulty]
                f.write(f"{difficulty.capitalize()}: {stats:.1%} ({count} questions)\n")
            f.write("\nDETAILED QUESTION RESULTS\n")
            f.write("-" * 25 + "\n")
            for i, result in enumerate(results, 1):
                f.write(f"\nQuestion {i} ({result['difficulty']}):\n")
                f.write(f"  Question: {result['question']}\n")
                f.write(f"  LLM Response: {result['llm_response']}\n")
                f.write(f"  Expected Answer: {result['expected_answer']}\n")
                f.write(f"  Accuracy: {result['accuracy']:.1%}\n")
                f.write(f"  Tokens Used: {result['tokens_used']}\n")
                f.write(f"  Attempts: {result['attempts']}\n")
                f.write(f"  Shows Work: {result['shows_work']}\n")

        self.last_summary_path = summary_path
        print(f"[Done] Gemini results saved: {summary_path}")


def main():
    dataset_path = "lacrosse_women_ncaa_div1_2022_2023.csv"
    if not os.path.exists(dataset_path):
        raise FileNotFoundError(f"Dataset not found: {dataset_path}")

    print(f"[OK] Dataset located: {dataset_path}")

    # Prefer GEMINI_API_KEY; allow GEMINI_API_KEY_2 as fallback for compatibility
    gemini_api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GEMINI_API_KEY_2")
    if not gemini_api_key:
        raise ValueError("GEMINI_API_KEY not found in .env")

    model_name = os.getenv("GEMINI_MODEL", "models/gemini-pro-latest")
    evaluator = GeminiEvaluator(
        api_key=gemini_api_key,
        dataset_path=dataset_path,
        model=model_name,
    )

    print("\n===== Running Gemini-only evaluation =====\n")
    summary = evaluator.run_evaluation(save_results=True)

    if evaluator.last_summary_path:
        print(f"\n[Info] Summary file: {evaluator.last_summary_path}")
    else:
        print("\n[Warn] Summary file path not set.")


if __name__ == "__main__":
    main()
