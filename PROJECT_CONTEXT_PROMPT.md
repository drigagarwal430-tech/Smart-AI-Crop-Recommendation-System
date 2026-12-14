# SmartCrop AI project context prompt

Copy the text below into a new ChatGPT conversation. For best results, attach the project folder or open the repository in the coding workspace so ChatGPT can inspect the actual files before making changes.

---

You are helping me continue a B.Tech minor project called **Smart AI Crop Recommendation System** (the Streamlit interface brands it **SmartCrop AI**). I lost the earlier ChatGPT conversation, so treat the repository as the source of truth. First inspect the current files and Git status before proposing or editing anything. Do not assume an old conversation or this summary overrides the code.

## Project purpose

The project recommends a crop based on soil nutrient and environmental measurements, then presents model confidence rankings, a feature-sensitivity explanation, crop-related dataset statistics, and a comparison of farmer inputs with the dataset's observed range for the predicted crop. It collects farmer and land information and attempts to save a recommendation and associated measurements in MySQL. The application is an academic/minor project and its dataset-derived ranges and model probabilities are informational; they are not validated agronomic advice or guarantees of yield.

## Current implementation (verified from repository)

- Main app: `app.py`, a single-page Streamlit dashboard with farmer details, soil/weather inputs, a “recommend” action, top-five model probabilities, feature sensitivity output and chart, knowledge-graph factor table/visual, farmer-condition range comparison, and MySQL persistence.
- Model: `models/crop_model.pkl`, loaded by `modules/prediction_engine.py` and `modules/explanation.py` using joblib. `modules/model_training.py` trains a `RandomForestClassifier(n_estimators=100, random_state=42)` from the dataset using an 80/20 stratified split with `random_state=42`, reports metrics and feature importances, then saves the model. Training that script overwrites the current model file.
- Dataset: `dataset/Crop_recommendation.csv`, verified as 2,200 rows and 8 columns: `N`, `P`, `K`, `temperature`, `humidity`, `ph`, `rainfall`, `label`. It contains 22 crop labels with 100 rows per class. Do not infer geographic coverage or units beyond what the code/UI says.
- Prediction: `modules/prediction_engine.py` builds a one-row DataFrame in the seven model feature columns, predicts the top class and sorts `predict_proba` values to return the top five.
- Explanation: `modules/explanation.py` compares the predicted crop probability for the submitted values with the probability after replacing each feature individually with that feature's median over the entire dataset. It calls the absolute difference “Importance” and sorts by it. This is a one-feature-at-a-time sensitivity method, not SHAP or causal attribution.
- Knowledge graph: `modules/knowledge_graph.py` constructs a NetworkX directed graph from the CSV on demand. Each of the seven factor nodes points to each crop node; edges store that crop's dataset mean/minimum/maximum. Helpers return crop factors, a single-crop subgraph, and statuses (“Below observed range”, “Within observed range”, “Above observed range”). These are descriptive dataset statistics, not validated crop requirements. Graph construction rereads the CSV on each call.
- Database: `database/schema.sql` creates `smart_crop_db` and tables `farmers`, `soil_weather`, and `recommendations`, with foreign keys and cascading delete. `database/db_connection.py` connects to local MySQL as `root` using the `MYSQL_PASSWORD` environment variable. `database/save_records.py` writes the farmer, measurements, and predicted crop in one transaction and rolls back on exception. The app can still show a recommendation if saving fails.
- Tests/scripts present: `test_comparison.py`, `test_explanation.py`, `test_knowledge_graph.py`; `modules/data_analysis.py` and `modules/data_preprocessing.py` are exploratory scripts. Do not claim these have been run unless you actually run them.
- `README.md` documents applying `database/schema.sql` in MySQL Workbench and launching with `venv\Scripts\python.exe -m streamlit run app.py` after setting `MYSQL_PASSWORD` in PowerShell for that session. It also explains clearing that environment variable afterward.
- `requirements.txt` currently exists but is empty. A local `venv` directory is present, but dependencies/environment may differ on another machine. Inspect imports and provide a clean dependency list or setup instructions if asked; do not assume the venv is portable.
- There are also `app.py.backup`, an `archive` folder, an `Old app.py` folder, documents, and other supporting files. Inspect them only when relevant; do not silently treat backups/archive as the active implementation.

## Important cautions and known limitations

- Do not expose, copy, or commit secrets. `Database Password.txt` exists in the repository workspace; treat it as sensitive and do not read it or include any password/credential in responses, generated context, logs, or Git changes. Keep database credentials in environment variables or a suitable ignored secret store.
- The current app and several scripts use working-directory-relative paths such as `models/crop_model.pkl` and `dataset/Crop_recommendation.csv`; launching from the project root is expected. If improving portability, use robust paths and consider packaging/model validation.
- The `app.py` source visibly contains mojibake in emoji/special characters (for example `ðŸ...` and `Â°C`), likely an encoding issue. Check before editing and preserve intended text while fixing it carefully if that is in scope.
- The UI explains the sensitivity output as relative probability changes, but it should not be presented as causal reasoning or proof that a particular soil factor caused the crop result.
- Database persistence creates a new farmer row for every successful recommendation; there is no farmer identity matching, history page, or database read/report UI in the current code.
- Inputs have some simple bounds (e.g., pH 0–14, humidity 0–100, nutrients/rainfall nonnegative), but no comprehensive validation against the training data or agronomic ranges.
- The displayed database navigation anchor is present only in the result flow, so its behavior before a recommendation may need review.
- The app page advertises sections for farmer analysis and database, but these are rendered in the successful recommendation flow. Verify Streamlit rerun behavior before changing state/session handling.
- Git showed recent commits “Improve database setup guidance and app dashboard”, “Add crop recommendation project”, and “Initial commit”. At the time this prompt was generated, several untracked supporting documents/files existed; check `git status` afresh and never discard or overwrite user work.

## Main files

```text
app.py
modules/
  prediction_engine.py
  model_training.py
  explanation.py
  knowledge_graph.py
  data_analysis.py
  data_preprocessing.py
  farmer.py, soil.py, weather.py, field.py, fertilizer.py, crop.py
database/
  schema.sql
  db_connection.py
  save_records.py
dataset/Crop_recommendation.csv
models/crop_model.pkl
test_comparison.py
test_explanation.py
test_knowledge_graph.py
README.md
```

Several small modules (`farmer.py`, `soil.py`, `weather.py`, `field.py`, `fertilizer.py`, `crop.py`) currently appear to be simple dataset inspection or scaffolding; inspect before treating them as active application features. `modules/recommendation.py` also loads the model and offers a similar recommendation helper, but the active `app.py` imports `recommend_crop` from `modules.prediction_engine.py`.

## How to work with me

When I request an upgrade:

1. Inspect the current implementation, relevant files, and Git status first. Preserve existing user work and avoid editing backups or unrelated files.
2. Explain the intended changes briefly, then implement the complete requested feature in the existing architecture unless a redesign is necessary. Ask a concise question only when a material requirement cannot be reasonably inferred.
3. Keep ML claims accurate, protect credentials, and clearly distinguish dataset observations from real-world agronomic guidance.
4. Do not run tests or verification commands unless I ask you to test/verify; if I do ask, report exactly what ran and the outcome. Do not claim success without evidence.
5. At the end, summarize files changed, behavior added/fixed, and any setup or data migration steps I need to perform.

Start by telling me you have read this context, then inspect the repository and ask what upgrade I want to work on next.

---

This prompt was generated from a repository inspection. Verify all details against the current code before making project changes.
