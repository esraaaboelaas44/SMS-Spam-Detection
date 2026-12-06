# SMS Spam Detection (NLP Project)

A machine-learning system that reads a text message and predicts **SPAM (1)** or **HAM (0)**,
built with the concepts of **Lecture 3** (regular expressions, text normalization, word types/tokens,
stemming/lemmatization, minimum edit distance).

## Project structure

```
sms_spam_project/
├── spam.csv                 # dataset (SMS Spam Collection, Kaggle copy)
├── spam_detection.ipynb     # the full NLP workflow: EDA -> preprocessing -> models -> evaluation -> save
├── preprocessing.py         # clean_text(): used by BOTH the notebook and the app
├── edit_distance.py         # minimum edit distance (Lecture 3 bonus)
├── classifier.py            # loads the saved model and classifies one message
├── app.py                   # Streamlit demo
├── requirements.txt
├── PRESENTATION_GUIDE.md    # how to explain the project to your professor
├── models/                  # created by the notebook (vectorizer, model, model_info.json)
└── figures/                 # created by the notebook (all charts as PNG, ready for slides)
```

## 1. Install

Python 3.9+ is recommended.

```bash
cd sms_spam_project
python -m venv venv
# Windows:  venv\Scripts\activate        macOS/Linux:  source venv/bin/activate
pip install -r requirements.txt
```

The NLTK stop-word list and WordNet are downloaded automatically the first time they are needed
(internet connection required once).

## 2. Train the model — run the notebook FIRST

```bash
jupyter notebook spam_detection.ipynb
```

Choose **Kernel → Restart & Run All**. It takes a few minutes at most. It creates `models/` and `figures/`.
The app needs `models/`, so run the notebook before the app.

**Google Colab:** upload `spam.csv`, `preprocessing.py`, `edit_distance.py`, `classifier.py` and the notebook,
then Run all. (The Streamlit app needs a local computer.)

## 3. Run the interactive app (Streamlit)

```bash
streamlit run app.py
```

Your browser opens at http://localhost:8501. Paste a message, click **Check Message**, and you get
SPAM/HAM, the confidence, and (optionally) the cleaned text. The app only *classifies* text —
it never sends or stores anything.

## 4. Run the React frontend (Vite + React)

The modern web frontend is in `/frontend`.

```bash
# Terminal 1: Start the backend API
uvicorn main:app --reload --port 8000

# Terminal 2: Start the frontend dev server
cd frontend
npm install          # first time only
npm run dev
```

Frontend runs at http://localhost:5173 and proxies `/api` to the backend on port 8000.

**Production build:**

```bash
cd frontend
npm run build
npm run preview      # serves the built app
```

The production bundle size is reported at the end of `npm run build`.

## Methodology in short

| Stage | What we do | Why |
|---|---|---|
| Load | `encoding="latin-1"`, keep `v1`/`v2`, ham=0, spam=1 | file is not UTF-8; other columns are empty |
| Clean data | drop missing values and **exact duplicate messages** (before splitting) | duplicates in both train and test would inflate the scores |
| EDA | class balance, length, word count, word types vs tokens, top words, special patterns | understand the data, spot imbalance, decide what to keep |
| Preprocessing | regex placeholders → case folding → regex cleaning → tokenization → stop words → lemmatization/stemming | normalize noisy SMS text; keep spam signals (numbers, money, URLs) as placeholder tokens |
| Split | 80/20, stratified, `random_state=42` | same spam ratio in both parts; reproducible |
| Recipe choice | 8 preprocessing recipes compared by 5-fold CV on the **training set only** | test the cleaning decisions instead of assuming them |
| Models | Multinomial Naive Bayes, Logistic Regression, Linear SVM (calibrated) + TF-IDF, tuned with `GridSearchCV` (training data only) | compare simple, suitable text models |
| Selection | highest **spam-class F1** (ties → spam recall) in cross-validation | the data is imbalanced; accuracy is misleading |
| Test | evaluated once on the untouched 20 % test set | honest estimate |
| Save | vectorizer + model + `model_info.json` | the app loads these; nothing is hardcoded |

**Leakage prevention:** the TF-IDF vectorizer is fitted only on training data (inside a `Pipeline`);
the test set is never used for tuning; the notebook also checks that the saved model reproduces
the notebook's test predictions when fed the *raw* text (so training and app preprocessing are identical).

## Where are the results?

Nothing is typed in by hand. Run the notebook and see:
* Section 6: which preprocessing recipe won
* Section 7: cross-validated comparison of the 3 models
* Section 8: test-set accuracy, precision, recall, F1, confusion matrices
* Section 12: an auto-generated summary
* `models/model_info.json`: the final numbers used by the app's sidebar

## Lecture 3 → implementation map

| Lecture concept | Where |
|---|---|
| Regular expressions (`re.compile/sub/findall/split`, `\d \s \w \b`, `[^...]`, `+ ? {m,n}`) | `preprocessing.py`, notebook §3.5, §4.1 |
| E-mail / phone class activity | notebook §4.1 (and why we adapted the phone pattern) |
| Word types vs. word tokens | notebook §3.3 and §4.6 |
| Tokenization | `preprocessing.tokenize`, notebook §4.3 |
| Case folding | `preprocessing.case_fold`, notebook §4.4 |
| Stemming vs. lemmatization | notebook §4.5, compared on real data in §6 |
| Minimum edit distance | `edit_distance.py`, notebook §9, app bonus panel |
| Sentence segmentation, finite-state automata | deliberately not used (explained in §4.8) |

## Limitations
* Small, English-only, older dataset; new spam styles are not covered.
* Bag-of-words ignores word order/context.
* The decision threshold is 0.5; lowering it trades more false alarms for fewer missed spam.

## Troubleshooting
* **"Missing ... in models"** in the app → run the notebook first.
* **NLTK download error** → check your internet connection, or run once in Python: `import nltk; nltk.download("stopwords"); nltk.download("wordnet"); nltk.download("omw-1.4")`.
* **`ModuleNotFoundError: preprocessing`** → start Jupyter/Streamlit from inside the `sms_spam_project` folder.
* **Scikit-learn version warning when loading the model** → re-run the notebook in the same environment you run the app in.

## Frontend Design Rationale

| Design Decision | Skill | Implementation |
|---|---|---|
| System font stacks (system-ui, ui-monospace) — no external font downloads | frontend-design | tokens.css lines 34-35 |
| Fluid typography and spacing with clamp() | modern-web-design | tokens.css lines 8-14, 38-44 |
| CSS custom properties for light/dark theming with prefers-color-scheme | modern-web-design | tokens.css lines 59-213 |
| Separate spam/ham semantic colors per theme (WCAG AA verified) | frontend-design | tokens.css lines 85-97, 164-176 |
| Highlights and tokens don't rely on color alone (wavy underline + color) | frontend-design | main.css lines 287-320, 330-360 |
| Reduced motion respected via prefers-reduced-motion media query | modern-web-design | tokens.css lines 216-232 |
| Signature feature: Original message with highlights shown directly (not collapsed) | frontend-design | ResultPanel.jsx lines 98-104 |
| Collapsible sections for progressive disclosure (signals, cleaned text, tokens, look-alikes) | frontend-design | ResultPanel.jsx, CollapsibleSection.jsx |
| Visible focus outlines (3px solid) with :focus-visible | modern-web-design | tokens.css lines 256-266 |
| Probability bar with 0.5 threshold marker (no animation library) | modern-web-design | ProbabilityBar.jsx, main.css lines 130-160 |
| Production bundle: 74 kB gzipped JS, 4.1 kB gzipped CSS | modern-web-design | npm run build output |

## Accessibility Verification

Run the WCAG contrast check:
```bash
python scripts/check_contrast.py
```
