"""
AmbuLink ING-02 - Mini projet OCR bilingue (FR/AR)
Usage:
    python main.py
    python main.py --image samples/company_fr.png --lang fra --output outputs/fr.json
Prérequis système: Tesseract OCR + langues fra et ara.
"""
import argparse
import json
import re
from pathlib import Path
import os
import cv2
import re
import pytesseract
import cv2
import pytesseract
from pytesseract import Output

pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Users\user\tesseract.exe"
)
ROOT = Path(__file__).resolve().parent

def preprocess(image_path: Path):
    image = cv2.imread(str(image_path))
    if image is None:
        raise FileNotFoundError(f"Image introuvable: {image_path}")
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    # Agrandissement utile pour les petits caractères
    gray = cv2.resize(gray, None, fx=1.5, fy=1.5, interpolation=cv2.INTER_CUBIC)
    denoised = cv2.GaussianBlur(gray, (3, 3), 0)
    processed = cv2.adaptiveThreshold(
        denoised, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY, 31, 11
    )
    return processed

def run_ocr(image_path: Path, lang: str):
    processed = preprocess(image_path)
    # PSM 6: bloc de texte uniforme. OEM 3: moteur par défaut.
    config = "--oem 3 --psm 6"
    text = pytesseract.image_to_string(processed, lang=lang, config=config)
    data = pytesseract.image_to_data(
        processed, lang=lang, config=config, output_type=Output.DICT
    )
    confidences = []
    for value in data["conf"]:
        try:
            value = float(value)
            if value >= 0:
                confidences.append(value)
        except (TypeError, ValueError):
            pass
    mean_confidence = round(sum(confidences) / len(confidences), 2) if confidences else None
    return text, mean_confidence

def normalize(s: str) -> str:
    s = s.strip()
    s = re.sub(r"\s+", " ", s)
    return s.strip(" :؛،.-")

def extract_french(text: str):
    lines = [normalize(x) for x in text.splitlines() if normalize(x)]
    result = {"company_name": None, "tax_id": None, "address": None}
    for i, line in enumerate(lines):
        low = line.lower()
        if "nom de l'entreprise" in low or "nom de l’entreprise" in low:
            result["company_name"] = normalize(re.split(r":", line, maxsplit=1)[-1])
        elif "matricule fiscal" in low or "identifiant fiscal" in low:
            result["tax_id"] = normalize(re.split(r":", line, maxsplit=1)[-1])
        elif "adresse" in low:
            result["address"] = normalize(re.split(r":", line, maxsplit=1)[-1])
    # Repli: lignes contenant un identifiant fiscal de type tunisien
    if not result["tax_id"]:
        m = re.search(r"\b\d{6,8}\s*[A-Z]\s*/\s*[A-Z]\s*/\s*[A-Z]\s*/\s*\d{3}\b", text, re.I)
        if m: result["tax_id"] = re.sub(r"\s+", "", m.group(0)).upper()
    return result


def extract_arabic(text: str):
    lines = [line.strip() for line in text.splitlines() if line.strip()]

    result = {
        "company_name": None,
        "tax_id": None,
        "address": None
    }

    for line in lines:

        # Extraction du nom
        if "اسم الشركة" in line:
            value = re.sub(r"اسم\s*الشركة", "", line)
            value = re.sub(r"^[\s:؛،\[\]ل|!]+", "", value)
            result["company_name"] = normalize(value)

        # Extraction de l'adresse
        elif "العنوان" in line:
            value = re.sub(r"العنوان", "", line)
            value = re.sub(r"^[\s:؛،\[\]ل|!]+", "", value)
            result["address"] = normalize(value)
            result["address"] = result["address"].replace(",", "،")

        # Extraction du matricule fiscal
        elif "المعرف" in line or "الجبائي" in line:
            match = re.search(
                r"\d{6,8}\s*[A-Z]\s*/\s*[A-Z]\s*/\s*[A-Z]\s*/\s*\d{3}",
                line,
                re.IGNORECASE
            )
            if match:
                result["tax_id"] = re.sub(
                    r"\s+", "", match.group(0)
                ).upper()

    return result

def extract_tax_id_from_crop(image_path):
    image = cv2.imread(str(image_path))

    if image is None:
        print("ERREUR : image introuvable")
        return None

    crop = image[480:565, 200:850]

    crop = cv2.resize(
        crop,
        None,
        fx=4,
        fy=4,
        interpolation=cv2.INTER_CUBIC
    )

    gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)

    gray = cv2.threshold(
        gray,
        0,
        255,
        cv2.THRESH_BINARY + cv2.THRESH_OTSU
    )[1]

    os.makedirs("outputs", exist_ok=True)
    cv2.imwrite("outputs/tax_id_crop.png", gray)

    text = pytesseract.image_to_string(
        gray,
        lang="eng",
        config="--oem 3 --psm 7 "
        "-c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789/"
    )

    print("\n===== DEBUG OCR MATRICULE FISCAL =====")
    print(repr(text))
    print("======================================")

    pattern = r"\d{6,8}\s*[A-Z]\s*/\s*[A-Z]\s*/\s*[A-Z]\s*/\s*\d{3}"

    match = re.search(pattern, text, re.IGNORECASE)

    if match:
        return re.sub(r"\s+", "", match.group(0)).upper()

    return None
def process(image_path: Path, lang: str, language_name: str):
    raw_text, confidence = run_ocr(image_path, lang)
    fields = extract_french(raw_text) if language_name == "fr" else extract_arabic(raw_text)

    return {
        "source_image": str(image_path.name),
        "language": language_name,
        "extracted_data": fields,
        "ocr_mean_confidence": confidence,
        "raw_ocr_text": raw_text.strip()
    }

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--image", help="Traiter une seule image")
    parser.add_argument("--lang", default="fra", help="Langue Tesseract: fra ou ara")
    parser.add_argument("--output", help="Chemin du JSON pour une image")
    args = parser.parse_args()

    if args.image:
        image_path = Path(args.image)
        language_name = "ar" if "ara" in args.lang else "fr"
        result = process(image_path, args.lang, language_name)
        output = Path(args.output or ROOT / "outputs" / f"{language_name}.json")
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        jobs = [
            (ROOT / "samples" / "company_fr.png", "fra", "fr"),
            (ROOT / "samples" / "company_ar.png", "ara", "ar"),
        ]
        results = [process(path, lang, name) for path, lang, name in jobs]
        output = ROOT / "outputs" / "results.json"
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"Résultats enregistrés dans: {output}")
        print(json.dumps(results, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
