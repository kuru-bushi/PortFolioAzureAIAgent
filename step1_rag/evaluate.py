"""
Step 1 — 評価スクリプト
rag-mini-wikipedia の Q&A 918 件でRAGを評価し、メトリクスを JSON に保存する。

実行:
  python step1_rag/evaluate.py [--num 50]

オプション:
  --num N  評価件数（デフォルト: 50、全件は 918）
"""
import os
import json
import argparse
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv
from datasets import load_dataset
from azure.ai.evaluation import (
    GroundednessEvaluator,
    RelevanceEvaluator,
    CoherenceEvaluator,
    FluencyEvaluator,
)
from rag_pipeline import run as rag_run

load_dotenv(Path(__file__).parent.parent / ".env")

OPENAI_API_KEY = os.environ["OPENAI_API_KEY"]

# azure-ai-evaluation が使う モデル設定
MODEL_CONFIG = {
    "azure_endpoint": os.environ.get("AZURE_OPENAI_ENDPOINT", ""),
    "api_key": os.environ.get("AZURE_OPENAI_KEY", ""),
    "azure_deployment": os.environ.get("AZURE_OPENAI_DEPLOYMENT_CHAT", "gpt-4o"),
    "api_version": os.environ.get("AZURE_OPENAI_API_VERSION", "2024-02-01"),
}

# Azure OpenAI が未設定の場合は OpenAI API で代替
if not MODEL_CONFIG["azure_endpoint"]:
    MODEL_CONFIG = {
        "api_key": OPENAI_API_KEY,
        "azure_endpoint": "https://api.openai.com/v1",
        "azure_deployment": "gpt-4o",
        "api_version": "",
    }


def evaluate(num_samples: int) -> dict:
    print(f"Q&A データを読み込み中...")
    qa_dataset = load_dataset("rag-datasets/rag-mini-wikipedia", "question-answer", split="test")
    samples = list(qa_dataset)[:num_samples]
    print(f"  {len(samples)} 件を評価")

    groundedness = GroundednessEvaluator(model_config=MODEL_CONFIG)
    relevance    = RelevanceEvaluator(model_config=MODEL_CONFIG)
    coherence    = CoherenceEvaluator(model_config=MODEL_CONFIG)
    fluency      = FluencyEvaluator(model_config=MODEL_CONFIG)

    scores = {"groundedness": [], "relevance": [], "coherence": [], "fluency": []}
    results = []

    for i, sample in enumerate(samples):
        question     = sample["question"]
        ground_truth = sample["answer"]

        rag_result = rag_run(question)
        answer     = rag_result["answer"]
        context    = "\n".join(c["content"] for c in rag_result["contexts"])

        row = {
            "question":     question,
            "ground_truth": ground_truth,
            "answer":       answer,
            "context":      context,
        }

        try:
            row["groundedness"] = groundedness(response=answer, context=context)["groundedness"]
            row["relevance"]    = relevance(query=question, response=answer)["relevance"]
            row["coherence"]    = coherence(query=question, response=answer)["coherence"]
            row["fluency"]      = fluency(response=answer)["fluency"]

            for k in scores:
                scores[k].append(row[k])
        except Exception as e:
            row["eval_error"] = str(e)

        results.append(row)

        if (i + 1) % 10 == 0:
            print(f"  進捗: {i+1}/{len(samples)}")

    avg = {k: round(sum(v) / len(v), 3) if v else 0 for k, v in scores.items()}
    return {"timestamp": datetime.now().isoformat(), "num_samples": len(samples), "avg_scores": avg, "details": results}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--num", type=int, default=50, help="評価件数")
    args = parser.parse_args()

    metrics = evaluate(args.num)

    out_dir = Path(__file__).parent / "docs"
    out_dir.mkdir(exist_ok=True)
    out_path = out_dir / "baseline_metrics.json"
    out_path.write_text(json.dumps(metrics, ensure_ascii=False, indent=2))

    print(f"\n=== 評価結果（ベースライン）===")
    for k, v in metrics["avg_scores"].items():
        print(f"  {k}: {v}")
    print(f"\n保存先: {out_path}")


if __name__ == "__main__":
    main()
