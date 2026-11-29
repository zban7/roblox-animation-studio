"""Consolidation with explicit reviewer attribution and benchmark anchors."""
from statistics import mean

from .core import number, private_path, read


def consolidate(manifest):
    studies = {}
    candidates = []
    for label, path in manifest["runs"].items():
        study = read(private_path(path))
        spec, analysis = study["spec"], study["analysis"]
        for index, event in enumerate(analysis["observations"]):
            candidates.append({**event, "id": f"{label}:{index}",
                               "start_source_s": round(spec["start_s"] + event["start_s"], 6),
                               "end_source_s": round(spec["start_s"] + event["end_s"], 6),
                               "status": "pendente de verificação"})
        studies[label] = {"spec": spec, "usage": study["usage"], "latency_s": study["latency_s"],
                          "equivalente_pago_usd": study["estimated_paid_equivalent_usd"],
                          **{key: analysis[key] for key in ("inferences", "hypotheses", "suggestions", "limitations")}}
    by_id = {item["id"]: item for item in candidates}
    facts = []
    for item in manifest.get("verified_facts", []):
        if any(not isinstance(item[key], str) or not item[key].strip()
               for key in ("description", "reviewer", "evidence")):
            raise ValueError("Cada fato exige descrição, revisor e evidência rastreável.")
        stamp = number(item["source_s"])
        if stamp < 0:
            raise ValueError("Timestamp de fato inválido.")
        facts.append(item)
        if item.get("candidate_id"):
            by_id[item["candidate_id"]]["status"] = "revisado com evidência"
    comparison = {}
    for label, matches in manifest.get("comparisons", {}).items():
        errors = []
        false_positive = 0
        misses = 0
        for match in matches:
            reference = match.get("reference_s")
            predicted = match.get("candidate_id")
            if reference is None and predicted is None:
                raise ValueError("Cada comparação exige âncora ou candidato.")
            if reference is None:
                false_positive += 1
            elif predicted is None:
                misses += 1
            else:
                errors.append(abs(by_id[predicted]["start_source_s"] - number(reference)))
        comparison[label] = {"matched": len(errors), "false_positives": false_positive, "misses": misses,
                             "mean_absolute_error_s": mean(errors) if errors else None,
                             "max_absolute_error_s": max(errors) if errors else None}
    hashes = {study["spec"]["source_sha256"] for study in studies.values()}
    if len(hashes) > 1:
        raise ValueError("Compare apenas execuções da mesma fonte.")
    local = []
    for path in manifest.get("local_evidence", []):
        evidence = read(private_path(path))
        if hashes and evidence["source_sha256"] not in hashes:
            raise ValueError("Evidência local pertence a outra fonte.")
        local.append({"path": str(private_path(path)), "phase": evidence["phase"],
                      "window_s": [evidence["start_s"], evidence["end_s"]]})
    return {"verified_facts": facts, "model_observations": candidates, "runs": studies,
            "comparisons": comparison, "local_evidence": local,
            "user_observations": manifest.get("user_observations", [])}
