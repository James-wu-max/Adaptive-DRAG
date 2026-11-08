"""Analyze a matched Original_DRAG/S2G_DRAG benchmark extension."""
import argparse
import json
import math
import random
import statistics
from pathlib import Path


def mcnemar(original, variant):
    original_only = sum(a == 1 and b == 0 for a, b in zip(original, variant))
    variant_only = sum(a == 0 and b == 1 for a, b in zip(original, variant))
    discordant = original_only + variant_only
    p = min(1.0, 2 * sum(math.comb(discordant, k)
                         for k in range(min(original_only, variant_only) + 1))
             / 2 ** discordant) if discordant else 1.0
    return {"original_only_correct": original_only,
            "variant_only_correct": variant_only,
            "p_exact_unadjusted": p}


def bootstrap_f1(original, variant, seed, iterations=10000):
    differences = [b["f1"] - a["f1"] for a, b in zip(original, variant)]
    rng = random.Random(seed)
    means = sorted(sum(rng.choice(differences) for _ in differences) / len(differences)
                   for _ in range(iterations))
    return {"delta": statistics.mean(differences),
            "ci95": [means[int(iterations * .025)], means[int(iterations * .975) - 1]]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-dir", type=Path, required=True)
    parser.add_argument("--samples", type=Path, required=True)
    parser.add_argument("--out-dir", type=Path)
    args = parser.parse_args()
    run = args.run_dir.resolve()
    samples_path = args.samples.resolve()
    out_dir = (args.out_dir or (run / "analysis")).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    contract = json.loads((run / "comparison_contract.json").read_text(encoding="utf-8"))
    runtime = contract["runtime"]
    def folder_name(file_map):
        return Path(next(iter(file_map.values()))["path"]).parent.name
    conditions = {
        "model": folder_name(runtime["model_files"]),
        "encoder": folder_name(runtime["encoder_files"]),
        "corpus": Path(runtime["corpus"]["path"]).name,
        "index": Path(runtime["index"]["path"]).name,
        **{key: runtime[key] for key in ("topk", "max_input", "max_new_tokens", "seed", "temperature",
                                          "backend", "gpu_memory_utilization", "max_num_seqs")},
    }
    variants = contract["variants"]
    ids = contract["ordered_ids"]
    if "Original_DRAG" not in variants or "S2G_DRAG" not in variants:
        raise ValueError("Run must include Original_DRAG and S2G_DRAG")
    sample_rows = [json.loads(line) for line in samples_path.read_text(encoding="utf-8").splitlines()
                   if line.strip()]
    sample_map = {(row["dataset"], row["id"]): row for row in sample_rows}
    manifest_path = samples_path.with_name("manifest.json")
    sample_manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
    for dataset, ordered_ids in ids.items():
        selected = [row["id"] for row in sample_rows if row["dataset"] == dataset]
        if selected != ordered_ids:
            raise ValueError(f"Frozen sample IDs differ from contract for {dataset}")

    records = {}
    for path in (run / "records").glob("*/*.json"):
        record = json.loads(path.read_text(encoding="utf-8"))
        key = (record["dataset"], record["id"], record["variant"])
        if key in records:
            raise ValueError("Duplicate record: " + repr(key))
        sample = sample_map.get(key[:2])
        if sample is None or record["question"] != sample["question"]:
            raise ValueError("Question/sample mismatch: " + repr(key))
        if "golden_answers" in record and record["golden_answers"] != sample["golden_answers"]:
            raise ValueError("Gold answer/sample mismatch: " + repr(key))
        records[key] = record
    expected = {(dataset, sample_id, variant)
                for dataset, ordered_ids in ids.items()
                for sample_id in ordered_ids for variant in variants}
    if expected != records.keys():
        raise ValueError(f"Incomplete grid: missing={len(expected-records.keys())}, "
                         f"extra={len(records.keys()-expected)}")

    original_name = "Original_DRAG"
    comparisons = [variant for variant in variants if variant != original_name]
    result = {"datasets": {}, "variants": variants, "ordered_ids": ids,
              "runtime_conditions": conditions,
              "sample_file": str(samples_path), "sample_counts": {d: len(v) for d, v in ids.items()},
              "sample_manifest": sample_manifest,
              "sample_scope": sample_manifest.get("evaluation_scope", "Development split; paired within this run, not an independent held-out test.")}
    lines = ["# Paired DRAG retrieval comparison", "",
             "## Material Passport", "",
             f"- ID: {run.name}", "- Type: matched end-to-end code experiment",
             "- Status: ANALYZED", f"- Outputs: analysis.json, frozen sample manifest, and {len(records)} method-level records.",
             f"- Run directory: `{run}`", "",
             "Frozen dev samples are paired by ID and question for all listed methods. "
             "All method predictions belong to the frozen run contract. "
             "Metrics use the project's normalized exact-match and token F1 scorer.",
             f"Runtime: {conditions['model']}, {conditions['encoder']}, {conditions['corpus']}, "
             f"Top-{conditions['topk']}, seed={conditions['seed']}, temperature={conditions['temperature']}, "
             f"max_new_tokens={conditions['max_new_tokens']}, max_input={conditions['max_input']}.",
             f"Sample selection: {sample_manifest.get('selection', 'frozen from the supplied sample file')}; "
             f"seed={sample_manifest.get('seed', 'not recorded')}.", "",
             "All reported EM McNemar p-values are Holm-adjusted across the added method comparisons "
             "within each dataset. F1 bootstrap intervals are percentile intervals and are not "
             "multiple-comparison adjusted.", ""]
    for dataset_index, dataset in enumerate(ids):
        base = [records[(dataset, sample_id, original_name)] for sample_id in ids[dataset]]
        result["datasets"][dataset] = {}
        lines += [f"## {dataset} (n={len(base)})", "",
                  "| Method | EM | F1 | ΔEM | Original-only / method-only correct | McNemar p raw / Holm | "
                  "LLM calls | Retrieval calls | Mean tokens | Total tokens | Errors |",
                  "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
        for variant_index, variant in enumerate(variants):
            rows = [records[(dataset, sample_id, variant)] for sample_id in ids[dataset]]
            test = mcnemar([row["em"] for row in base], [row["em"] for row in rows])
            metric = {
                "n": len(rows), "errors": sum(row["status"] != "completed" for row in rows),
                "em": statistics.mean(row["em"] for row in rows),
                "f1": statistics.mean(row["f1"] for row in rows),
                "delta_em": statistics.mean(row["em"] for row in rows)
                            - statistics.mean(row["em"] for row in base),
                "mcnemar": test,
                "f1_bootstrap": bootstrap_f1(base, rows, 2024 + dataset_index * 100 + variant_index),
                "llm_calls": statistics.mean(row["llm_calls"] for row in rows),
                "retriever_calls": statistics.mean(row["retriever_calls"] for row in rows),
                "tokens": statistics.mean(row["total_tokens"] for row in rows),
                "total_tokens": sum(row["total_tokens"] for row in rows),
                "prompt_tokens": sum(row["prompt_tokens"] for row in rows),
                "completion_tokens": sum(row["completion_tokens"] for row in rows),
            }
            result["datasets"][dataset][variant] = metric
        ranked = sorted((result["datasets"][dataset][variant]["mcnemar"]["p_exact_unadjusted"], variant)
                        for variant in comparisons)
        adjusted = {}
        running = 0.0
        for index, (raw, variant) in enumerate(ranked):
            running = max(running, min(1.0, (len(ranked) - index) * raw))
            adjusted[variant] = running
        for variant in variants:
            metric = result["datasets"][dataset][variant]
            metric["mcnemar"][f"p_holm_{len(comparisons)}"] = adjusted.get(variant)
            p_holm = adjusted.get(variant)
            p_holm_text = f"{p_holm:.4f}" if p_holm is not None else "—"
            lines.append(
                f"| {variant} | {metric['em']:.3f} | {metric['f1']:.3f} | "
                f"{metric['delta_em']:+.3f} | "
                f"{metric['mcnemar']['original_only_correct']}/"
                f"{metric['mcnemar']['variant_only_correct']} | "
                f"{metric['mcnemar']['p_exact_unadjusted']:.4f}/{p_holm_text} | "
                f"{metric['llm_calls']:.2f} | {metric['retriever_calls']:.2f} | "
                f"{metric['tokens']:.0f} | {metric['total_tokens']} | {metric['errors']} |"
            )
        lines.append("")
        for variant in comparisons:
            ci = result["datasets"][dataset][variant]["f1_bootstrap"]
            lines.append(f"- {variant} paired F1 bootstrap: Δ={ci['delta']:+.4f}, "
                         f"95% CI [{ci['ci95'][0]:+.4f}, {ci['ci95'][1]:+.4f}].")
        lines.append("")

    summary = json.loads((run / "summary.json").read_text(encoding="utf-8"))
    result["run"] = {key: summary.get(key) for key in
                      ("completed_method_samples", "target_method_samples", "physical_generation_calls",
                       "physical_generation_tokens", "physical_retrieval_queries", "elapsed_seconds", "status")}
    (out_dir / "analysis.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n",
                                           encoding="utf-8")
    (out_dir / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps({"report": str(out_dir / "report.md"), "variants": len(variants),
                      "datasets": result["sample_counts"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
