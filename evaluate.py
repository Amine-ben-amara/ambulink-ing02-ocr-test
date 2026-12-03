"""Évalue outputs/results.json par comparaison exacte avec ground_truth.json."""
import json
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent

def normalize(value):
    if value is None:
        return ""
    value = unicodedata.normalize("NFKC", str(value))
    value = re.sub(r"\s+", " ", value).strip()
    return value.casefold()

def main():
    truth = json.loads((ROOT / "ground_truth.json").read_text(encoding="utf-8"))
    result_path = ROOT / "outputs" / "results.json"
    if not result_path.exists():
        raise SystemExit("Lance d'abord: python main.py")
    results = json.loads(result_path.read_text(encoding="utf-8"))
    total = correct = 0
    per_language = {}
    for item in results:
        filename = item["source_image"]
        expected = truth[filename]
        actual = item["extracted_data"]
        lang = item["language"]
        per_language.setdefault(lang, {"correct": 0, "total": 0})
        print(f"\\n{filename}")
        for field in ("company_name", "tax_id", "address"):
            ok = normalize(expected[field]) == normalize(actual.get(field))
            total += 1
            per_language[lang]["total"] += 1
            if ok:
                correct += 1
                per_language[lang]["correct"] += 1
            print(f"  {'OK' if ok else 'ERREUR'} - {field}")
            if not ok:
                print(f"    attendu : {expected[field]}")
                print(f"    obtenu  : {actual.get(field)}")
    print("\\n=== ÉVALUATION ===")
    print(f"Exactitude stricte globale: {correct}/{total} = {100*correct/total:.2f}%")
    for lang, scores in per_language.items():
        pct = 100 * scores["correct"] / scores["total"] if scores["total"] else 0
        print(f"Langue {lang}: {scores['correct']}/{scores['total']} = {pct:.2f}%")
    print("Note: cette mesure compare les 6 champs aux données de référence. "
          "La confiance Tesseract n'est pas une mesure de précision.")

if __name__ == "__main__":
    main()
