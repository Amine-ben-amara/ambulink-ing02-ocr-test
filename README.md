# AmbuLink ING-02 — OCR bilingue FR/AR

## Objectif
Extraire automatiquement le nom de l'entreprise, le matricule fiscal et l'adresse depuis deux fiches fictives (française et arabe), puis produire du JSON.

## Arborescence
- `samples/company_fr.png` : fiche française fictive
- `samples/company_ar.png` : fiche arabe fictive
- `main.py` : prétraitement OpenCV, OCR Tesseract, extraction et export JSON
- `evaluate.py` : comparaison automatique des champs extraits avec les valeurs attendues
- `ground_truth.json` : valeurs de référence pour l'évaluation
- `outputs/` : résultats produits à l'exécution

## 1. Installation
Installer Python 3.10+ puis les dépendances:
```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# Linux/macOS:
source .venv/bin/activate
pip install -r requirements.txt
```

Installer aussi **Tesseract OCR** (ce n'est pas un paquet Python), puis vérifier que la commande `tesseract` est accessible dans le PATH. Installer les packs de langue `fra` et `ara`.
Vérifier:
```bash
tesseract --list-langs
```
La liste doit contenir `fra` et `ara`. Sous Windows, si nécessaire, ajouter le chemin de Tesseract au PATH ou configurer `pytesseract.pytesseract.tesseract_cmd` dans `main.py`.

## 2. Exécution
Depuis le dossier du projet:
```bash
python main.py
```
Le fichier `outputs/results.json` sera créé avec les deux résultats. Puis lance `python evaluate.py` pour calculer l'exactitude stricte sur les six champs.
Pour une seule image:
```bash
python main.py --image samples/company_fr.png --lang fra --output outputs/fr.json
python main.py --image samples/company_ar.png --lang ara --output outputs/ar.json
```

## 3. Méthodologie
1. Lecture de l'image avec OpenCV.
2. Conversion en niveaux de gris, agrandissement, réduction du bruit et seuillage adaptatif.
3. Reconnaissance optique par Tesseract avec le modèle linguistique approprié (`fra` ou `ara`).
4. Extraction des champs par règles/expressions régulières.
5. Export JSON en UTF-8 avec `ensure_ascii=False`, afin de conserver les caractères arabes.

## 4. Évaluation à présenter
Le script `evaluate.py` compare automatiquement les trois champs extraits aux valeurs de `ground_truth.json`.
**Exactitude stricte des champs** = nombre de champs exactement corrects / 6 × 100.
Présenter aussi séparément le taux de réussite par langue (champs corrects / 3 × 100).
La confiance moyenne Tesseract est un indicateur OCR, pas une mesure de précision métier. Ne pas la présenter comme une accuracy.

Ne pas annoncer un score avant d'avoir exécuté le programme et vérifié les six champs. Si un champ est incorrect, documenter l'erreur et éventuellement effectuer une correction manuelle explicitement signalée.

## 5. Limites et pistes d'amélioration
- Les règles d'extraction dépendent des libellés et de la mise en page.
- L'arabe peut être plus sensible à la qualité d'image, à la police, à la segmentation et aux chiffres/lettres latins du matricule.
- Pour un usage réel, ajouter validation du format fiscal, gestion des champs manquants, plusieurs modèles de mise en page, seuil de confiance et revue humaine.
- Tester sur des scans inclinés, flous, compressés ou photographiés en conditions variées.

## Données
Toutes les sociétés, adresses et identifiants de ce projet sont fictifs et destinés uniquement à une démonstration.
### Limitations et pistes d'amélioration

Le prototype atteint actuellement une exactitude stricte de 83,33 % sur les six champs évalués.

La reconnaissance des documents français est entièrement fonctionnelle sur les exemples testés. Pour le document arabe, le nom de l'entreprise et l'adresse sont correctement extraits.

La principale difficulté concerne le matricule fiscal alphanumérique dans le document arabe. La reconnaissance OCR actuelle ne permet pas encore de récupérer cette valeur avec suffisamment de fiabilité.

**Pistes d'amélioration :**
- Optimisation du prétraitement des images et du recadrage des champs.
- Ajustement des paramètres OCR selon le type de document et la langue.
- Utilisation d'un moteur OCR multilingue plus performant.
- Ajout d'une étape de validation des données extraites.