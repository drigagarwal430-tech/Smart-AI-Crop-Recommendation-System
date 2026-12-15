
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import networkx as nx
from datetime import date, timedelta

from modules.prediction_engine import recommend_crop
from modules.explanation import explain_prediction
from database.save_records import save_farmer_details

from modules.knowledge_graph import (
    get_crop_factors,
    get_crop_subgraph,
    compare_crop_conditions
)
from modules.area_management import register_zone, update_zone, list_zones, set_zone_status
from modules.soil_sampling import add_sample, get_samples, representative_measurements
from modules.weather_service import fetch_daily_weather, store_weather, get_model_weather, MODEL_RAINFALL_DAYS
from modules.area_recommendation import recommend_for_area


# =====================================
# PAGE CONFIGURATION
# =====================================

st.set_page_config(
    page_title="Smart Crop Recommendation",
    page_icon="🌱",
    layout="wide"
)

# =====================================
# PREMIUM SMARTCROP AI DESIGN
# =====================================

st.markdown("""
<style>

/* SmartCrop dashboard theme */
:root {
    --ink: #17352b;
    --muted: #687b71;
    --green: #28734e;
    --line: #e3ebe4;
    --surface: #ffffff;
    --font-sans: "Segoe UI", "Inter", -apple-system, BlinkMacSystemFont, sans-serif;
}

.stApp {
    background: radial-gradient(ellipse at 88% 0%, #edf6ee 0%, transparent 34%), #f5f8f5;
    color: var(--ink);
    font-family: var(--font-sans);
}

html {
    scroll-behavior: smooth;
    scroll-padding-top: 2rem;
}

/* Hide default Streamlit decoration */
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}

/* Main content spacing */
.block-container {
    padding: 2.2rem 2.5rem 3.5rem;
    max-width: 1500px;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #153b2e 0%, #1c4b37 100%);
    border-right: 1px solid rgba(255,255,255,.08);
}

[data-testid="stSidebar"] * {
    color: #FFFFFF !important;
}

/* Main headings */
h1, h2, h3 {
    color: var(--ink) !important;
    font-weight: 700 !important;
    letter-spacing: -0.025em;
    line-height: 1.2 !important;
}

h1 { font-size: clamp(2rem, 3vw, 2.8rem) !important; }
h2 { font-size: 1.65rem !important; }
h3 { font-size: 1.15rem !important; }
[data-testid="stMarkdownContainer"] p { color: var(--muted); line-height: 1.65; }
[data-testid="stVerticalBlockBorderWrapper"] { background: var(--surface); border: 1px solid var(--line); border-radius: 16px; box-shadow: 0 8px 26px rgba(24, 62, 43, .045); }

/* Sidebar section links */
.side-nav-link {
    align-items: center;
    border: 1px solid transparent;
    border-radius: 10px;
    color: #e4efe7 !important;
    display: flex;
    gap: 0.8rem;
    margin: 0.25rem 0;
    padding: 0.72rem 0.8rem;
    text-decoration: none !important;
    transition: background-color 0.18s ease, border-color 0.18s ease, transform 0.18s ease;
}

.side-nav-link:hover {
    background: rgba(255, 255, 255, 0.1);
    border-color: rgba(255, 255, 255, 0.12);
    color: #ffffff !important;
    transform: translateX(2px);
}

.side-nav-index {
    color: #a9cbb4 !important;
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.08em;
}

/* Buttons: regular and form-submit buttons */
.stButton > button,
.stFormSubmitButton > button,
[data-testid="stBaseButton-primary"],
[data-testid="stBaseButton-secondary"] {
    background: linear-gradient(135deg, #28734e, #205c40);
    color: #ffffff !important;
    border: none;
    border-radius: 11px;
    min-height: 2.8rem;
    padding: 0.65rem 1.2rem;
    font-weight: 600;
    box-shadow: 0 5px 14px rgba(40, 115, 78, .18);
    transition: transform .18s ease, box-shadow .18s ease;
}

.stButton > button *,
.stFormSubmitButton > button *,
[data-testid="stBaseButton-primary"] *,
[data-testid="stBaseButton-secondary"] * {
    color: #ffffff !important;
    opacity: 1 !important;
}

.stButton > button:hover,
.stFormSubmitButton > button:hover,
[data-testid="stBaseButton-primary"]:hover,
[data-testid="stBaseButton-secondary"]:hover {
    background: #173f32;
    color: white;
    border: none;
    transform: translateY(-1px);
    box-shadow: 0 8px 18px rgba(40, 115, 78, .24);
}

/* Input fields */
.stTextInput input,
.stNumberInput input {
    border-radius: 10px;
    border: 1px solid #d8e3da;
    background-color: #FFFFFF;
    min-height: 2.75rem;
}

[data-testid="stTextInput"] label, [data-testid="stNumberInput"] label { color: #355345; font-weight: 600; }
[data-testid="stMetric"] { background: #f7faf7; border: 1px solid var(--line); padding: 15px 18px; border-radius: 13px; }
[data-testid="stMetricValue"] { color: var(--ink); }

/* Data tables */
[data-testid="stDataFrame"] {
    border: 1px solid #E0E8DE;
    border-radius: 10px;
}

/* Dividers */
hr {
    border-color: #e2ebe3;
    margin: 1.8rem 0;
}

@media (max-width: 760px) { .block-container { padding: 1.2rem 1rem 2rem; } }

</style>
""", unsafe_allow_html=True)


# =====================================
# SIDEBAR BRANDING
# =====================================

with st.sidebar:

    st.markdown("# 🌱 SmartCrop AI")

    st.caption("INTELLIGENT AGRICULTURE")

    st.divider()

    st.markdown("### Navigation")

    navigation_links = (
        ("01", "🌾 Crop Recommendation", "section-crop-recommendation"),
        ("02", "🧪 Soil Analysis", "section-soil-analysis"),
        ("03", "🤖 Explainable AI", "section-explainable-ai"),
        ("04", "🌐 Knowledge Graph", "section-knowledge-graph"),
        ("05", "📊 Farmer Analysis", "section-farmer-analysis"),
        ("06", "💾 Database", "section-database"),
    )
    st.markdown(
        "".join(
            f'<a class="side-nav-link" href="#{anchor}">'
            f'<span class="side-nav-index">{number}</span>'
            f'<span>{label}</span></a>'
            for number, label, anchor in navigation_links
        ),
        unsafe_allow_html=True
    )

    st.divider()

    st.caption("Powered by Machine Learning")
    st.caption("B.Tech Minor Project | 2026")


# =====================================
# APPLICATION HEADING
# =====================================




# =====================================
# APPLICATION HEADING
# =====================================


st.html("""
<div style="
    background: linear-gradient(120deg, #173F32, #367A50);
    padding: 30px;
    border-radius: 18px;
    margin-bottom: 25px;
    color: white;
">
    <div style="font-size:13px; letter-spacing:2px; color:#D8E9D8;">
        SMART AGRICULTURE PLATFORM
    </div>

    <h1 style="color:#FFFFFF !important; font-size:36px; margin:12px 0;">
        🌱 SmartCrop AI
    </h1>

    <p style="color:#E2F0E3; font-size:16px;">
        Intelligent Crop Recommendation & Soil Analysis
    </p>

    <p style="color:#D0E4D2; font-size:13px;">
        Explainable AI Using Soil-Crop Knowledge Graph
    </p>
</div>
""")

st.write(
    "Make informed crop decisions using soil nutrients, "
    "weather conditions and machine learning."
)

st.divider()


st.divider()


# =====================================
# 1. FARMER INFORMATION
# =====================================


# =====================================
# 1. FARMER INFORMATION
# =====================================

st.markdown("""
<div style="background:#FFFFFF; padding:22px;
border:1px solid #E1E9DF; border-radius:15px;
margin-bottom:15px;">
    <h3 style="color:#173F32;">👨‍🌾 Farmer Information</h3>
    <p style="color:#718078; font-size:13px;">
        Enter the farmer's name and location.
    </p>
</div>
""", unsafe_allow_html=True)

farmer_col1, farmer_col2 = st.columns(2)

with farmer_col1:
    farmer_name = st.text_input(
        "Farmer Name",
        placeholder="Enter farmer's full name"
    )

with farmer_col2:
    location = st.text_input(
        "Location",
        placeholder="Village, district or city"
    )

st.divider()



# =====================================
# 2. AREA SOIL AND WEATHER INPUTS
st.html('<div id="section-soil-analysis"></div>')
st.markdown("### Area Soil & Weather Inputs")
st.caption("Select a registered zone, add soil samples and refresh area weather.")

with st.expander("Register a farming zone"):
    candidates = pd.read_csv("data/nearby_reference_points.csv")
    st.subheader("Select an existing reference location")
    with st.form("register_existing_reference"):
        candidate_name = st.selectbox("Reference location", candidates.locality.tolist())
        candidate = candidates[candidates.locality == candidate_name].iloc[0]
        existing_zone_name = st.text_input("Farm / farming zone name for this location")
        existing_notes = st.text_input("Remarks (optional)")
        register_existing = st.form_submit_button("Add farm at selected location")
    if register_existing:
        try:
            created_zone_id = register_zone(existing_zone_name, "West Bengal", "Paschim Bardhaman", candidate.block,
                candidate.locality, candidate.latitude, candidate.longitude,
                notes=existing_notes or f"Reference point from CGWB ({candidate.source_year}); verify actual zone locally.")
            st.session_state["newly_registered_area_id"] = created_zone_id
            st.success("Farm area registered with Pending status.")
        except Exception as exc:
            st.error(f"Could not register reference point: {exc}")

    if "show_custom_area_form" not in st.session_state:
        st.session_state.show_custom_area_form = False
    if st.button("Add new location" if not st.session_state.show_custom_area_form else "Cancel adding location",
                 key="toggle_custom_area_form"):
        st.session_state.show_custom_area_form = not st.session_state.show_custom_area_form
    if st.session_state.show_custom_area_form:
        st.subheader("Add a new reference location")
        st.caption("Use this if your locality is not in the reference-location list. Enter coordinates from a trusted source.")
        with st.form("register_custom_reference"):
            c1,c2=st.columns(2)
            zone_state=c1.text_input("State",value="West Bengal")
            zone_district=c2.text_input("District",value="Paschim Bardhaman")
            c3,c4=st.columns(2)
            zone_block=c3.text_input("Block/subdivision (optional)")
            zone_locality=c4.text_input("Locality/village")
            zone_name=st.text_input("Farm / farming zone name")
            c5,c6=st.columns(2)
            zone_lat=c5.number_input("Latitude",min_value=-90.0,max_value=90.0,value=0.0,format="%.7f")
            zone_lon=c6.number_input("Longitude",min_value=-180.0,max_value=180.0,value=0.0,format="%.7f")
            zone_coverage=st.text_input("Geographical coverage (optional)")
            zone_notes=st.text_input("Remarks (optional)")
            register_custom=st.form_submit_button("Save new location")
        if register_custom:
            try:
                if zone_lat == 0 and zone_lon == 0:
                    raise ValueError("Enter actual coordinates for this location.")
                created_zone_id = register_zone(zone_name,zone_state,zone_district,zone_block,zone_locality,zone_lat,zone_lon,
                    notes=zone_notes or None,coverage_description=zone_coverage or None)
                st.session_state["newly_registered_area_id"] = created_zone_id
                st.session_state.show_custom_area_form = False
                st.success("New location saved with Pending status.")
            except Exception as exc:
                st.error(f"Could not save new location: {exc}")

areas = list_zones()
area_map = {f"{a['zone_name']} - {a['locality_name']} [#{a['zone_id']}]": a for a in areas}
area_options = ["Select an area"] + list(area_map)
selected_area = st.selectbox("Farming area", area_options, index=0, key="farming_area_selector_v2")
area = area_map.get(selected_area)
soil = weather = None
if area:
    location = f"{area['locality_name']}, {area['district_name']}, {area['state_name']}"
    with st.expander("Add a soil sample"):
        with st.form("soil_sample_old_dashboard"):
            point = st.text_input("Sampling point ID")
            c1,c2,c3=st.columns(3)
            sample_n=c1.number_input("Nitrogen (N)",min_value=0.0)
            sample_p=c2.number_input("Phosphorus (P)",min_value=0.0)
            sample_k=c3.number_input("Potassium (K)",min_value=0.0)
            sample_ph=st.number_input("Soil pH",0.0,14.0,6.5)
            sample_date=st.date_input("Collection date",value=date.today())
            sample_source=st.text_input("Lab/source (optional)")
            save_sample=st.form_submit_button("Save sample")
        if save_sample:
            try:
                add_sample(area["zone_id"],point,float(area["latitude"]),float(area["longitude"]),sample_n,sample_p,sample_k,sample_ph,sample_date,sample_source)
                st.session_state.pop("area_recommendation_result", None)
                st.session_state.pop("area_recommendation_zone_id", None)
                st.success("Soil sample saved.")
            except Exception as exc: st.error(f"Could not save sample: {exc}")
    soil=representative_measurements(area["zone_id"])
    if soil:
        st.success(f"Loaded saved soil data automatically from {soil['sample_count']} sample point(s).")
        st.dataframe(pd.DataFrame([{
            "Soil measure": label,
            "Area value used": round(soil[key]["mean"], 2),
            "Lowest sample": round(soil[key]["min"], 2),
            "Highest sample": round(soil[key]["max"], 2),
            "Variation (std dev)": round(soil[key]["stddev"], 2),
        } for label, key in [("Nitrogen (N)", "nitrogen"), ("Phosphorus (P)", "phosphorus"),
                             ("Potassium (K)", "potassium"), ("Soil pH", "ph")]]),
            hide_index=True, use_container_width=True)
        with st.expander("View individual saved soil samples"):
            st.dataframe(pd.DataFrame(get_samples(area["zone_id"])), hide_index=True, use_container_width=True)
    else:
        st.info("No soil samples are saved for this area yet. Add a sample to enable recommendations.")
    if st.button("Refresh area weather"):
        try:
            today=date.today()
            records=fetch_daily_weather(float(area["latitude"]),float(area["longitude"]),today-timedelta(days=MODEL_RAINFALL_DAYS),today)
            store_weather(area["zone_id"],records)
            st.session_state.pop("area_recommendation_result", None)
            st.session_state.pop("area_recommendation_zone_id", None)
            st.success(f"Saved {len(records)} weather days.")
        except Exception as exc: st.error(f"Weather refresh failed: {exc}")
    weather=get_model_weather(area["zone_id"])
    st.caption(f"Weather period: {weather['days']} days" if weather else "Weather unavailable; refresh it before recommending.")
    if not area["is_verified"]: st.warning("This area must be verified before recommendations are enabled.")

if soil and weather:
    nitrogen = soil["nitrogen"]["mean"]
    phosphorus = soil["phosphorus"]["mean"]
    potassium = soil["potassium"]["mean"]
    ph = soil["ph"]["mean"]
    temperature = weather["temperature"]
    humidity = weather["humidity"]
    rainfall = weather["rainfall"]
else:
    nitrogen = phosphorus = potassium = ph = temperature = humidity = rainfall = None

# 4. CROP RECOMMENDATION
# =====================================

st.html('<div id="section-crop-recommendation"></div>')


# =====================================
# 4. CROP RECOMMENDATION
# =====================================

st.markdown("""
<div style="
    background: #FFFFFF;
    border: 1px solid #E1E9DF;
    border-radius: 15px;
    padding: 22px;
    margin-bottom: 18px;
">
    <h3 style="color:#173F32;">🔍 Crop Recommendation</h3>
    <p style="color:#718078; font-size:13px;">
        Analyze your farm conditions and discover a suitable crop
        using our trained machine learning model.
    </p>
</div>
""", unsafe_allow_html=True)

button_col1, button_col2, button_col3 = st.columns([1, 2, 1])

with button_col2:
    recommend_clicked = st.button(
        "🌱  Analyze & Recommend Crop",
        type="primary",
        use_container_width=True
    )

farmer_details_saved = None
if recommend_clicked and farmer_name.strip() and location.strip():
    farmer_details_saved = save_farmer_details(
        farmer_name.strip(),
        location.strip()
    )
    if not farmer_details_saved:
        st.warning(
            "Farmer details could not be saved to MySQL. "
            "Check MYSQL_PASSWORD and confirm database/schema.sql has been applied."
        )
    elif not area or not soil or not weather or not area["is_verified"]:
        st.success("Farmer details saved to MySQL.")

if recommend_clicked or (area and st.session_state.get("area_recommendation_zone_id") == area["zone_id"]):


    if not farmer_name.strip():

        st.warning(
            "Please enter the farmer name."
        )

    elif not location.strip():
        st.warning("Please enter a location or select a farming area.")

    elif not area:
        st.warning("Register and select a farming area first.")
    elif not soil:
        st.warning("Add at least one soil sample for this area.")
    elif not weather:
        st.warning("Refresh weather and save a complete 30-day period for this area.")
    elif not area["is_verified"]:
        st.warning("Only verified farming areas can receive recommendations.")
    else:

        # =====================================
        # RANDOM FOREST PREDICTION
        # =====================================

        try:
            if recommend_clicked:
                predicted_crop, results, explanation = recommend_for_area(area["zone_id"], soil, weather)
                st.session_state["area_recommendation_result"] = (predicted_crop, results, explanation)
                st.session_state["area_recommendation_zone_id"] = area["zone_id"]
            else:
                predicted_crop, results, explanation = st.session_state["area_recommendation_result"]
            prediction = predicted_crop
        except Exception as exc:
            st.error(f"Recommendation could not be completed: {exc}")
            st.stop()

        
        # =====================================
        # PREMIUM CROP RECOMMENDATION RESULT
        # =====================================

        
 

        st.html(f"""
        <div style="
            background: linear-gradient(120deg, #173F32, #367A50);
            padding: 28px;
            border-radius: 16px;
            margin-top: 20px;
            color: white;
        ">
            <p style="color:#D8E9D8; font-size:13px;
                    letter-spacing:2px; font-weight:bold;">
                YOUR SMART CROP RECOMMENDATION
            </p>
            <h2 style="color: #FFFFFF !important; font-size: 20px;">
    🌾 Recommended Crop
</h2>
<h1 style="
    color: #FFFFFF !important;
    font-size: 42px;
    font-weight: 800;
">
    {prediction.capitalize()}
</h1>
            <p style="color:#E2F0E3; font-size:14px;">
                Selected by the trained Random Forest model
            </p>
        </div>
        """)



        st.subheader("🏆 Top 5 Recommended Crops")

        for rank, (crop, score) in enumerate(results, start=1):

            st.markdown(
                f"**{rank}. {crop.capitalize()}**"
                f"&nbsp;&nbsp; {score * 100:.2f}%",
                unsafe_allow_html=True
            )

            st.progress(float(score))

        st.info(
            "These scores are model probability estimates, "
            "not guarantees of successful cultivation."
        )


        
    # =====================================
    # 5. EXPLAINABLE AI - FEATURE SENSITIVITY
    # =====================================

        st.html('<div id="section-explainable-ai"></div>')
        st.divider()

        st.header("🤖 Explainable AI (Feature Sensitivity Analysis)")

        st.caption(f"Area: {location} | Soil sample points: {soil['sample_count']} | Weather period: {weather['period_start']} to {weather['period_end']} ({weather['days']} days)")

        if recommend_clicked:
            if farmer_details_saved:
                st.success(
                    "Farmer details, soil samples, weather records, and crop "
                    "recommendation saved to MySQL."
                )
            else:
                st.warning(
                    "Soil samples, weather records, and crop recommendation were "
                    "saved, but farmer details could not be saved to MySQL."
                )

        st.write(
            f"The model recommended "
            f"**{predicted_crop.capitalize()}** "
            "based on the entered soil and weather conditions."
        )

        st.subheader("📊 Feature Sensitivity Results")

        st.dataframe(
            explanation[
                ["Feature", "Input Value", "Impact", "Importance"]
            ],
            use_container_width=True,
            hide_index=True
        )

        st.subheader("📈 Feature Importance")

        # A compact horizontal chart makes feature importance easier to scan.
        chart_data = explanation.sort_values("Importance", ascending=True)
        fig, ax = plt.subplots(figsize=(9, max(3.2, len(chart_data) * 0.48)), dpi=120)
        fig.patch.set_facecolor("#ffffff")
        ax.set_facecolor("#ffffff")
        bar_colors = ["#75ad83" if value >= 0 else "#d98b70" for value in chart_data["Impact"]]
        ax.barh(chart_data["Feature"], chart_data["Importance"], color=bar_colors,
                height=0.48, edgecolor="none", zorder=3)
        ax.scatter(chart_data["Importance"], chart_data["Feature"], color="#205c40",
                   s=30, zorder=4, edgecolors="white", linewidths=1)
        ax.set_xlabel("Relative importance", color="#687b71", labelpad=10)
        ax.grid(axis="x", color="#e7eee8", linewidth=0.9, zorder=0)
        for spine in ("top", "right", "left"):
            ax.spines[spine].set_visible(False)
        ax.spines["bottom"].set_color("#dce6dd")
        ax.tick_params(axis="y", length=0, colors="#355345", labelsize=10, pad=9)
        ax.tick_params(axis="x", colors="#829188", labelsize=9)
        ax.set_axisbelow(True)
        fig.tight_layout(pad=1.5)
        st.pyplot(fig, use_container_width=True)
        plt.close(fig)
        st.caption("Bar color reflects sensitivity direction: green is positive, terracotta is negative.")

        st.subheader("🔍 Understanding the Explanation")

        st.write(
            "Feature sensitivity analysis measures how the "
            "predicted crop probability changes when one input "
            "feature is replaced with its dataset median value."
        )

        st.write(
            "A positive impact means the original input supports "
            "a higher predicted probability compared with the "
            "median-replaced input."
        )

        st.write(
            "A negative impact means the median-replaced input "
            "produces a higher predicted probability."
        )

        st.write(
            "A larger absolute impact indicates a stronger "
            "sensitivity of the model prediction to that feature."
        )

        most_influential = explanation.iloc[0]["Feature"]

        st.success(
            f"Most influential feature for this prediction: "
            f"**{most_influential}**"
        )

        # =====================================
        # 6. SOIL-CROP KNOWLEDGE GRAPH
        # =====================================

        st.html('<div id="section-knowledge-graph"></div>')
        st.divider()

        st.header("🌐 Soil-Crop Knowledge Graph")

        st.write(
            "Explore the soil and weather information "
            "associated with the recommended crop."
        )

        crop_knowledge = get_crop_factors(predicted_crop)

        if crop_knowledge:

            st.subheader(
                f"Knowledge Graph Insights: "
                f"{predicted_crop.capitalize()}"
            )

            knowledge_df = pd.DataFrame(crop_knowledge)

            st.dataframe(
                knowledge_df,
                use_container_width=True,
                hide_index=True
            )

            st.success(
                f"The Knowledge Graph contains "
                f"{len(crop_knowledge)} factor relationships "
                f"for {predicted_crop.capitalize()}."
            )

            st.caption(
                "Dataset averages and ranges represent observed "
                "values, not scientifically validated optimum "
                "growing requirements."
            )

            # =====================================
            # 7. FARMER CONDITION COMPARISON
            # =====================================

            st.html('<div id="section-farmer-analysis"></div>')
            st.divider()

            st.subheader("📋 Farmer Condition Analysis")

            input_values = {
                "N": nitrogen,
                "P": phosphorus,
                "K": potassium,
                "temperature": temperature,
                "humidity": humidity,
                "ph": ph,
                "rainfall": rainfall
            }

            comparison_results = compare_crop_conditions(
                predicted_crop,
                input_values
            )

            comparison_df = pd.DataFrame(comparison_results)

            st.write(
                "Comparison of farmer-entered values with "
                "the observed dataset ranges for "
                f"{predicted_crop.capitalize()}."
            )

            st.dataframe(
                comparison_df,
                use_container_width=True,
                hide_index=True
            )

            within_count = sum(
                item["Status"] == "Within observed range"
                for item in comparison_results
            )

            below_count = sum(
                item["Status"] == "Below observed range"
                for item in comparison_results
            )

            above_count = sum(
                item["Status"] == "Above observed range"
                for item in comparison_results
            )

            col1, col2, col3 = st.columns(3)

            col1.metric("Within Range", within_count)
            col2.metric("Below Range", below_count)
            col3.metric("Above Range", above_count)

            st.caption(
                "These comparisons use observed dataset ranges. "
                "They are not scientifically validated crop-growing "
                "limits and do not guarantee successful cultivation."
            )

            # =====================================
            # 8. COMPACT VISUAL KNOWLEDGE GRAPH
            # =====================================

            st.divider()

            st.subheader("🌐 Visual Soil-Crop Knowledge Graph")

            crop_graph = get_crop_subgraph(predicted_crop)

            if crop_graph.number_of_nodes() > 0:

                factor_nodes = [
                    node
                    for node, data in crop_graph.nodes(data=True)
                    if data.get("node_type") == "factor"
                ]

                crop_nodes = [
                    node
                    for node, data in crop_graph.nodes(data=True)
                    if data.get("node_type") == "crop"
                ]

                positions = {
                    predicted_crop: (0, 0),
                    "Nitrogen": (0, 2.3),
                    "Phosphorus": (2.2, 1.4),
                    "Potassium": (2.35, -1.0),
                    "Temperature": (0, -2.3),
                    "Humidity": (-2.35, -1.0),
                    "Soil pH": (-2.2, 1.4),
                    "Rainfall": (-2.75, 0)
                }

                fig, ax = plt.subplots(
                    figsize=(10, 7),
                    dpi=140
                )
                fig.patch.set_facecolor("#f8fbf8")
                ax.set_facecolor("#f8fbf8")

                # Draw relationships
                nx.draw_networkx_edges(
                    crop_graph,
                    positions,
                    arrows=True,
                    arrowstyle="-|>",
                    arrowsize=11,
                    width=1.5,
                    edge_color="#91b59a",
                    alpha=0.8,
                    ax=ax
                )

                # Draw factor boxes
                for node in factor_nodes:

                    x, y = positions[node]

                    ax.text(
                        x, y,
                        node,
                        fontsize=8.5,
                        fontweight="bold",
                        ha="center",
                        va="center",
                        color="#244536",
                        bbox=dict(
                            boxstyle="round,pad=0.65,rounding_size=0.18",
                            facecolor="#e4f1e6",
                            edgecolor="#a9cfaf",
                            linewidth=1.2
                        )
                    )

                # Draw crop box
                for node in crop_nodes:

                    x, y = positions[node]

                    ax.text(
                        x, y,
                        node.capitalize(),
                        fontsize=12,
                        fontweight="bold",
                        ha="center",
                        va="center",
                        color="#ffffff",
                        bbox=dict(
                            boxstyle="round,pad=0.8",
                            facecolor="#205c40",
                            edgecolor="#16442f",
                            linewidth=1.8
                        )
                    )

                ax.set_xlim(-3.45, 3.15)
                ax.set_ylim(-2.9, 2.9)

                ax.set_aspect("equal")
                ax.axis("off")

                fig.tight_layout(pad=1.8)

                st.pyplot(
                    fig,
                    use_container_width=True
                )

                plt.close(fig)

                st.caption(
                    "Dark green: Recommended crop | "
                    "Light green: Soil and weather factors"
                )

            else:

                st.warning(
                    "Knowledge Graph could not be generated."
                )

        else:

            st.warning(
                "No Knowledge Graph information found "
                "for this crop."
            )


# =====================================
# APPLICATION FOOTER
# =====================================

st.divider()

st.caption(
    "Smart Crop Recommendation System | B.Tech Minor Project"
)
