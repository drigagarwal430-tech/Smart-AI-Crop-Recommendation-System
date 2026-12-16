# FasalMitra

- **Full project title:** FasalMitra – Explainable AI-Based Area-Wise Crop Recommendation System Using Soil-Crop Knowledge Graph
- **Tagline:** Your Farming Companion for Smarter Crop Choices.

FasalMitra is an AI-powered, area-based crop recommendation platform that combines
soil analysis, historical weather data, Machine Learning, Explainable AI and a
Soil-Crop Knowledge Graph to support informed crop selection.

## Run on Windows

From the project directory, apply the schema in MySQL Workbench by opening and
executing `database/schema.sql` as the local `root` user. It creates the database
and tables if they do not exist; it does not drop existing tables or records.
For an existing installation, also execute `database/farmer_land_area_nullable.sql`
to allow farmer records that do not include land area.

In PowerShell, set the MySQL password for this run and launch Streamlit from the
project virtual environment. The password is not saved in the repository:

```powershell
$securePassword = Read-Host "MySQL root password" -AsSecureString
$passwordPointer = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($securePassword)
try {
    $env:MYSQL_PASSWORD = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($passwordPointer)
}
finally {
    [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($passwordPointer)
}

.\venv\Scripts\python.exe -m streamlit run app.py
```

## Area-based pilot dashboard

Install dependencies with `python -m pip install -r requirements.txt`. Apply
`database/area_schema.sql` after the original `database/schema.sql`; this is an
additive migration and preserves the original tables and records. Set
`MYSQL_PASSWORD` as above, then launch the coordinate-based area pilot with:

```powershell
.\venv\Scripts\python.exe -m streamlit run area_dashboard.py
```

The dashboard uses Open-Meteo geocoding to return provider-supplied coordinates;
it does not seed candidate villages with guessed coordinates or assert that
they contain farmland. Verify coordinates and agricultural land locally before
marking a farming zone eligible. Geocoding and historical weather retrieval
require internet access. No Open-Meteo API key is needed for the public endpoints
used here.

The crop model's rainfall feature is not a daily precipitation measure. The area
pilot averages temperature and humidity across the latest 30 stored complete
daily records and sums daily precipitation over those same 30 days for the
model's rainfall input. This is an explicit initial proxy, not a demonstrated
equivalence to the original training data's rainfall period; local validation
and calibration remain necessary. Open-Meteo returns historical weather data
with daily timestamps; the records are stored by zone and source. Soil pH
representative value uses the mean hydrogen-ion concentration, converted back
to pH, rather than an arithmetic pH mean.

The initial pilot provides area registration, soil sampling, weather retrieval,
and verified-zone recommendations with database history inserts. It does not
provide authenticated coordinator accounts, editable boundary GIS, or a
cross-season history browser yet. Restrict access to the local dashboard and
verify zones through the responsible local coordinator before relying on the
verification flag.

If Streamlit is already running, stop it with `Ctrl+C` and restart it from the
PowerShell session where `MYSQL_PASSWORD` is set. After stopping the app, clear
the variable with `$env:MYSQL_PASSWORD = $null`.
