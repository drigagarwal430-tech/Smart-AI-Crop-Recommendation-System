# FasalMitra — project context prompt

Copy the prompt between the horizontal rules into a new ChatGPT conversation. If possible, open or attach the repository too. The repository is the source of truth; this overview is a guide and may become stale.

---

You are helping me continue **FasalMitra – Explainable AI-Based Area-Wise Crop Recommendation System Using Soil-Crop Knowledge Graph**, branded in the app as **FasalMitra**. Its tagline is **Your Farming Companion for Smarter Crop Choices.** FasalMitra is an AI-powered, area-based crop recommendation platform that combines soil analysis, historical weather data, Machine Learning, Explainable AI and a Soil-Crop Knowledge Graph to support informed crop selection. I want you to understand the existing project and its area-wise functionality before helping with future changes.

## How to work with this repository

- Inspect the relevant source files and `git status` before making changes. There may be existing user changes, moved files, or untracked files. Preserve them; do not reset, discard, or overwrite unrelated work.
- Treat the current source code and database scripts as authoritative when they conflict with this summary, README, backups, or old project documents.
- Make focused changes in the existing architecture. Do not edit backups or archived files unless I specifically ask.
- Protect credentials. Never read or reveal password files, copy credentials into source or prompts, or commit secrets. Use environment variables for local secrets.
- Keep claims about machine learning and agronomy accurate. Dataset ranges and model probability scores are informational, not validated farming advice or guarantees of yield.
- Unless I ask for tests or verification, do not run them; do not claim a test or check passed unless it was actually run. When I do ask, report exactly what ran and its outcome.
- At the end of requested code work, summarize the files changed, behavior affected, and any required setup or migration steps.
- Before starting a new task, briefly acknowledge this context, inspect the current repository, and ask what I want to work on if I have not already said.

## What the project does

This is a Streamlit crop recommendation application backed by a Random Forest model and a MySQL database. The main user flow now combines farmer details with **registered farming areas**: users select or register an area, add soil samples, retrieve weather for its coordinates, and request a crop recommendation only after the area is verified and has the required data. Results include a ranked crop list, feature-sensitivity explanation, crop-condition comparison, and knowledge-graph presentation.

The project also includes a separate password-gated local administrator dashboard for reviewing and maintaining registered areas.

## Area-wise changes and current workflow

The following describes the area functionality currently present in the workspace; it is not a claim that every optional feature is implemented.

1. **Area registration and geography**
   - The area input flow is in `app.py`. It supports adding a farming zone at a reference location from `data/nearby_reference_points.csv` or entering a custom location and coordinates.
   - New areas are registered as **Pending**, not automatically trusted. Reference locations are not proof that a farm exists there. A local coordinator must confirm the actual cultivated land and appropriate sampling locations before verification.
   - `modules/geographical_service.py` validates latitude/longitude, calculates distance, and provides an Open-Meteo geocoding helper. Do not claim the current `app.py` registration flow calls the geocoder unless the code is changed to do so.
   - `modules/area_management.py` provides parameterized area registration, editing, search/listing, status changes, and deactivation. The statuses are Pending, Verified, and Inactive. Coordinate bounds and required area names/locations are checked.

2. **Area-specific soil sampling**
   - Users can record a soil sample against a selected area, including sampling-point identifier and coordinates, nitrogen, phosphorus, potassium, pH, collection date, and optional source/remarks.
   - `modules/soil_sampling.py` retrieves stored samples and calculates a representative area summary (sample count, dates, means, min/max, and standard deviation).
   - Representative pH is computed in hydrogen-ion concentration space and converted back to pH; it is not a simple arithmetic mean. Only current samples contribute to the displayed representative values.
   - The app shows saved samples and the summary before recommendations. New samples clear the cached area recommendation in Streamlit session state.

3. **Area-specific weather**
   - `modules/weather_service.py` retrieves daily mean temperature, relative humidity, and precipitation from the Open-Meteo Historical Weather API for the selected area's coordinates, then stores records in MySQL.
   - The model's `rainfall` feature is not treated as one day's precipitation: the area workflow requires the latest 30 complete daily weather records, averages temperature and humidity over those records, and sums daily precipitation for the rainfall input. This is an explicit proxy; it is not proven equivalent to the original dataset's rainfall period and needs local calibration.
   - Weather retrieval requires internet access. The public Open-Meteo endpoints used here do not require an API key.
   - The current application expects a complete 30-day weather window before recommendations can be made.

4. **Verification-gated area recommendation**
   - `app.py` enables the area recommendation only when a zone is selected, has at least one usable soil sample, has a complete 30-day weather window, and is Verified.
   - `modules/area_recommendation.py` passes representative soil values and aggregated weather values to the existing prediction and explanation functions, then writes an area recommendation/history row to MySQL.
   - `app.py` separately saves farmer name/location through `database/save_records.py`. Do not assume the farmer record and area recommendation are one atomic transaction: they are handled through separate persistence paths.
   - The recommendation result is cached in Streamlit session state for display across reruns and is invalidated when soil or weather is refreshed.

5. **Area administration**
   - `admin_dashboard.py` is a separate Streamlit page for administrators. It requires `ADMIN_PASSWORD` in the environment, allows searching/viewing zones, editing their location details, and setting Pending, Verified, or Inactive status.
   - Verification requires an explicit confirmation that cultivated land and sampling locations were checked. Inactivation preserves historical soil, weather, and recommendation records.
   - `run_admin_dashboard.ps1` prompts interactively for MySQL and admin passwords, sets them only for the launched process, selects an available port starting at 8508, runs the admin dashboard, and clears the environment variables on exit.
   - The admin password is a simple environment-variable gate, not a full identity/account/role-management system. Do not describe this as production-grade authentication.

## Database structure and migration notes

- `database/schema.sql` creates the existing `smart_crop_db` database and legacy tables: `farmers`, `soil_weather`, and `recommendations`. It uses InnoDB, foreign keys, and cascading deletion for the legacy farmer-related records.
- `database/area_schema.sql` is an additive area schema. It adds `farming_zones`, `soil_samples`, `weather_records`, and `area_recommendations`; the area tables reference zones and use restrictive deletion to preserve referential history.
- `database/area_management_migration.sql` applies compatibility changes to an existing area installation, including the optional `coverage_description` and soil sample index/current-state adjustments. Inspect its current contents and the actual database before advising on migrations.
- `database/farmer_land_area_nullable.sql` changes the legacy farmers table so land area may be null.
- Apply the original schema before the area schema on a fresh setup. For an existing installation, review and apply only the needed additive/compatibility migrations; do not recommend destructive reset scripts unless explicitly requested.
- `database/db_connection.py` uses `MYSQL_PASSWORD` for the local MySQL connection. Do not put the password into source, docs, chat output, or command history.
- The legacy save helpers in `database/save_records.py` find or create a farmer by normalized name and location, update the most recent soil/weather row, and insert a recommendation. The current area flow uses its own soil/weather/recommendation persistence. Inspect call sites before changing either path.

## Machine learning and explanations

- Dataset: `dataset/Crop_recommendation.csv`, previously inspected as 2,200 rows with seven input features (`N`, `P`, `K`, `temperature`, `humidity`, `ph`, `rainfall`) and one crop-label column (`label`), 22 classes with 100 rows each. Recheck the file if the exact current data matters.
- Trained artifact: `models/crop_model.pkl`. `modules/prediction_engine.py` loads it with joblib, predicts a crop, and returns the top five class probabilities.
- `modules/explanation.py` changes one feature at a time to the whole-dataset median and measures the change in predicted-crop probability. The resulting “Impact”/“Importance” is a sensitivity comparison, not SHAP, causal attribution, or proof that a feature caused the prediction.
- `modules/knowledge_graph.py` builds a NetworkX graph from dataset-level crop/factor statistics and compares entered conditions to observed ranges. These ranges describe the dataset; they are not established agronomic thresholds.
- `modules/model_training.py` is the model-training script. Inspect its current implementation before relying on old model-training details or rerunning it; training may overwrite the existing artifact.

## Important files and their roles

```text
app.py                              Main farmer-facing Streamlit application
admin_dashboard.py                 Password-gated area administration UI
run_admin_dashboard.ps1            Local launcher for the admin dashboard
PROJECT_CONTEXT_PROMPT.md           This reusable project context
README.md                           Setup and usage notes; verify against current code
database/
  schema.sql                        Legacy database tables
  area_schema.sql                   Additive area tables
  area_management_migration.sql     Compatibility migration for area tables
  farmer_land_area_nullable.sql     Optional legacy farmer-table migration
  db_connection.py                  MySQL connection setup
  save_records.py                   Legacy farmer and recommendation persistence
modules/
  area_management.py                Area CRUD and status handling
  area_recommendation.py            Area inference and history persistence
  geographical_service.py           Coordinates, distance, geocoding helper
  soil_sampling.py                  Soil sample storage and representative summary
  weather_service.py                Open-Meteo retrieval and 30-day aggregation
  prediction_engine.py              Crop model prediction and ranking
  explanation.py                    Feature sensitivity
  knowledge_graph.py                Dataset-derived crop/factor graph
  model_training.py                 Model training
data/
  nearby_reference_points.csv       Reference locations used by the app UI
dataset/
  Crop_recommendation.csv           Crop training/analysis dataset
models/
  crop_model.pkl                    Trained model artifact
Test/                               Current test folder; inspect files before running
```

Other modules, notebooks, documents, backups, and archive folders exist. Inspect them only as relevant; do not treat them as active app code without confirming imports/call sites.

## Setup and workspace cautions

- The intended user-facing launch is from the project root using the local Windows virtual environment, for example `.\venv\Scripts\python.exe -m streamlit run app.py`; confirm current README and dependencies before giving exact setup instructions.
- The workspace currently has uncommitted changes and reorganization (including deleted tracked files and untracked replacement folders/files). Check `git status` in the live repository; do not assume the current file layout or discard any change.
- At the time this prompt was updated, `requirements.txt` appeared deleted in the worktree even though README refers to installing from it. Check the current status before advising installation. Do not invent a dependency manifest.
- Several paths are relative to the project root, such as the model, dataset, and reference-location CSV. Launch from the root unless the code is made path-independent.
- A sensitive `Database Password.txt` file may exist in the workspace. Do not open it or include its contents anywhere.
- README and code may disagree as features evolve. For example, confirm whether area registration uses reference points, custom coordinates, or geocoding by examining `app.py` and its call sites.

---

End of reusable project prompt. Check the actual repository and current Git status before making any changes.
