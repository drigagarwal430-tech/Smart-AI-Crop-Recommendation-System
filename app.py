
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
from modules.ui_theme import inject_theme, status_badge


# =====================================
# PAGE CONFIGURATION
# =====================================

st.set_page_config(
    page_title="FasalMitra – Smart Area-Based Crop Recommendation",
    page_icon="🌱",
    layout="wide"
)

# =====================================
# PREMIUM FASALMITRA DESIGN
# =====================================

inject_theme("""
.sc-hero {
    background: #14532D;
    border: 1px solid #14532D;
    border-radius: 20px;
    padding: 28px 32px;
    margin-bottom: 18px;
    color: #FFFFFF;
}
.sc-hero h1 { color: #FFFFFF !important; margin: 6px 0 8px; }
.sc-hero p { color: #DCEADF !important; margin: 4px 0; }
.sc-hero-kicker { color: #BFD9C6 !important; font-size: .76rem; font-weight: 800; letter-spacing: .14em; }
.sc-hero-copy { max-width: 760px; }
""")


# =====================================
# SIDEBAR BRANDING
# =====================================

with st.sidebar:

    st.markdown(
        '<div style="padding:.25rem 0 .15rem;"><div style="font-size:1.45rem;font-weight:800;">🌱 FasalMitra</div>'
        '<div style="color:#BFD7C6;font-size:.72rem;font-weight:700;letter-spacing:.12em;margin-top:.25rem;">PRECISION AGRICULTURE</div></div>',
        unsafe_allow_html=True,
    )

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

    st.caption("Decision support powered by machine learning")
    st.caption("Smart Agriculture Dashboard")


st.markdown(
    """
    <div class="sc-hero">
        <div class="sc-hero-kicker">SMART AGRICULTURE PLATFORM</div>
        <h1>FasalMitra</h1>
        <p style="font-size:1.08rem;font-weight:650;">FasalMitra – Smart Area-Based Crop Recommendation</p>
        <p style="font-weight:650;">Your Farming Companion for Smarter Crop Choices.</p>
        <p class="sc-hero-copy">AI-powered area-based recommendations combining soil analysis, historical weather, Machine Learning, Explainable AI and a Soil-Crop Knowledge Graph.</p>
    </div>
    """,
    unsafe_allow_html=True,
)


# =====================================
# 1. FARMER INFORMATION
# =====================================


# =====================================
# 1. FARMER INFORMATION
# =====================================

with st.container(border=True):
    st.markdown('<div class="sc-section-kicker">Farmer profile</div>', unsafe_allow_html=True)
    st.markdown("#### Farmer Information")
    st.caption("Enter the farmer details used for this recommendation.")
    farmer_col1, farmer_col2 = st.columns(2)
    with farmer_col1:
        farmer_name = st.text_input(
            "Farmer name",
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
st.markdown('<div class="sc-section-kicker">Farm operations</div>', unsafe_allow_html=True)
st.markdown("### Area, Soil & Weather")
st.caption("Manage the farming area and verify the field conditions used for recommendation.")

with st.expander("Register or add a farming zone", expanded=False):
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

registered_count = len(areas)
verified_count = sum(1 for area_item in areas if area_item["status"] == "Verified")
try:
    soil_sample_count = sum(len(get_samples(area_item["zone_id"])) for area_item in areas)
except Exception:
    soil_sample_count = 0

latest_weather_end = None
for area_item in areas:
    try:
        area_weather = get_model_weather(area_item["zone_id"])
        if area_weather and (latest_weather_end is None or area_weather["period_end"] > latest_weather_end):
            latest_weather_end = area_weather["period_end"]
    except Exception:
        continue

st.markdown('<div class="sc-section-kicker">Dashboard overview</div>', unsafe_allow_html=True)
overview_cols = st.columns(4)
overview_items = [
    ("Registered zones", str(registered_count)),
    ("Verified zones", str(verified_count)),
    ("Soil samples", str(soil_sample_count)),
    ("Latest weather update", latest_weather_end or "Unavailable"),
]
for column, (label, value) in zip(overview_cols, overview_items):
    with column:
        st.markdown(
            f'<div class="sc-card"><div class="sc-card-label">{label}</div><div class="sc-card-value">{value}</div></div>',
            unsafe_allow_html=True,
        )

area_options = ["Select an area"] + list(area_map)
selected_area = st.selectbox("Farming area", area_options, index=0, key="farming_area_selector_v2")
area = area_map.get(selected_area)
soil = weather = None
if area:
    location = f"{area['locality_name']}, {area['district_name']}, {area['state_name']}"
    status_html = status_badge(area["status"])
    st.markdown(
        f"""
        <div class="sc-card" style="margin:.8rem 0 1rem;">
            <div style="display:flex;justify-content:space-between;align-items:start;gap:1rem;">
                <div>
                    <div class="sc-card-label">Selected farming area</div>
                    <div style="font-size:1.18rem;font-weight:800;color:#1F2937;margin:.25rem 0;">
                        {area['zone_name']}
                    </div>
                    <div style="color:#6B7280;">{area['locality_name']}, {area['district_name']}, {area['state_name']}</div>
                </div>
                {status_html}
            </div>
            <div style="margin-top:.8rem;color:#6B7280;font-size:.86rem;">
                Latitude {float(area['latitude']):.5f} &nbsp; | &nbsp; Longitude {float(area['longitude']):.5f}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    with st.expander("Add a soil sample", expanded=True):
        with st.form("soil_sample_old_dashboard"):
            st.markdown("**Sampling point details**")
            point = st.text_input("Sampling point ID", placeholder="e.g. Plot A-01")
            sample_source=st.text_input("Lab/source (optional)", placeholder="Lab or field coordinator")
            st.markdown("**Soil measurements**")
            c1,c2,c3=st.columns(3)
            sample_n=c1.number_input("Nitrogen (N)",min_value=0.0)
            sample_p=c2.number_input("Phosphorus (P)",min_value=0.0)
            sample_k=c3.number_input("Potassium (K)",min_value=0.0)
            sample_ph=st.number_input("Soil pH",0.0,14.0,6.5)
            save_sample=st.form_submit_button("Save sample")
        if save_sample:
            try:
                add_sample(area["zone_id"],point,float(area["latitude"]),float(area["longitude"]),sample_n,sample_p,sample_k,sample_ph,date.today(),sample_source)
                st.session_state.pop("area_recommendation_result", None)
                st.session_state.pop("area_recommendation_zone_id", None)
                st.success("Soil sample saved.")
            except Exception as exc: st.error(f"Could not save sample: {exc}")
    soil=representative_measurements(area["zone_id"])
    if soil:
        st.success(f"Representative soil data loaded from {soil['sample_count']} sample point(s).")
        with st.container(border=True):
            st.markdown("#### Soil summary")
            st.caption("Area values are representative averages used by the recommendation workflow.")
            st.dataframe(pd.DataFrame([{
                "Soil measure": label,
                "Average used": round(soil[key]["mean"], 2),
                "Minimum": round(soil[key]["min"], 2),
                "Maximum": round(soil[key]["max"], 2),
                "Standard deviation": round(soil[key]["stddev"], 2),
            } for label, key in [("Nitrogen (N)", "nitrogen"), ("Phosphorus (P)", "phosphorus"),
                                 ("Potassium (K)", "potassium"), ("Soil pH", "ph")]]),
                hide_index=True, use_container_width=True)
        with st.expander("View individual saved soil samples"):
            samples_df = pd.DataFrame(get_samples(area["zone_id"])).drop(columns=["collected_on"], errors="ignore")
            st.dataframe(samples_df, hide_index=True, use_container_width=True)
    else:
        st.info("No soil samples are saved for this area yet. Add a sample to enable recommendations.")
    with st.container(border=True):
        st.markdown("#### Weather conditions")
        weather_action, weather_status = st.columns([1, 2])
        with weather_action:
            if st.button("Fetch Weather Data", use_container_width=True):
                try:
                    today=date.today()
                    records=fetch_daily_weather(float(area["latitude"]),float(area["longitude"]),today-timedelta(days=MODEL_RAINFALL_DAYS),today)
                    store_weather(area["zone_id"],records)
                    st.session_state.pop("area_recommendation_result", None)
                    st.session_state.pop("area_recommendation_zone_id", None)
                    st.success(f"Weather updated: {len(records)} observation days saved.")
                except Exception as exc:
                    st.error(f"Weather fetch failed: {exc}")
        weather=get_model_weather(area["zone_id"])
        with weather_status:
            if weather:
                st.success(
                    f"Observations available: {weather['period_start']} to {weather['period_end']} "
                    f"({weather['days']} days)"
                )
            else:
                st.warning("Weather unavailable. Fetch data before recommending.")
        if weather:
            m1, m2, m3, m4 = st.columns(4)
            m1.metric("Avg. temperature", f"{weather['temperature']:.1f} °C")
            m2.metric("Avg. humidity", f"{weather['humidity']:.1f}%")
            m3.metric("Total rainfall", f"{weather['rainfall']:.1f} mm")
            m4.metric("Observation period", f"{weather['days']} days")
    if not area["is_verified"]:
        st.warning("This area must be verified before recommendations are enabled.")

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

with st.container(border=True):
    st.markdown('<div class="sc-section-kicker">Model decision support</div>', unsafe_allow_html=True)
    st.markdown("### Crop Recommendation")
    st.caption("Analyze the selected area using saved soil measurements and the latest complete 30-day weather period.")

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
        st.warning("Fetch weather data and save a complete 30-day period for this area.")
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

        
 

        st.markdown(
            f"""
            <div class="sc-card" style="background:#14532D;border-color:#14532D;margin-top:1rem;padding:26px;">
                <div style="color:#C0D8C7;font-size:.76rem;font-weight:800;letter-spacing:.12em;text-transform:uppercase;">
                    Top recommended crop
                </div>
                <div style="color:#FFFFFF;font-size:2.35rem;font-weight:850;margin:.35rem 0;">
                    🌾 {prediction.capitalize()}
                </div>
                <div style="color:#DCEADF;">Selected by the trained Random Forest model</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        recommendation_left, recommendation_right = st.columns([1.15, 1])
        with recommendation_left:
            with st.container(border=True):
                st.markdown("#### Top 5 predicted crops")
                for rank, (crop, score) in enumerate(results, start=1):
                    percentage = float(score) * 100
                    rank_label = "Highest ranked" if rank == 1 else f"Rank {rank}"
                    st.markdown(
                        f'<div style="display:flex;justify-content:space-between;margin:.45rem 0 .15rem;">'
                        f'<strong>{rank_label} · {crop.capitalize()}</strong>'
                        f'<span style="color:#6B7280;">{percentage:.2f}%</span></div>',
                        unsafe_allow_html=True,
                    )
                    st.progress(float(score))
                st.caption("These scores are model probability estimates, not guarantees of successful cultivation.")
        with recommendation_right:
            with st.container(border=True):
                st.markdown("#### Field conditions used")
                s1, s2 = st.columns(2)
                s1.metric("Nitrogen (N)", f"{nitrogen:.2f}")
                s2.metric("Phosphorus (P)", f"{phosphorus:.2f}")
                s3, s4 = st.columns(2)
                s3.metric("Potassium (K)", f"{potassium:.2f}")
                s4.metric("Soil pH", f"{ph:.2f}")
                w1, w2, w3 = st.columns(3)
                w1.metric("Temperature", f"{temperature:.1f} °C")
                w2.metric("Humidity", f"{humidity:.1f}%")
                w3.metric("Rainfall", f"{rainfall:.1f} mm")


        
    # =====================================
    # 5. EXPLAINABLE AI - FEATURE SENSITIVITY
    # =====================================

        st.html('<div id="section-explainable-ai"></div>')
        st.divider()

        with st.container(border=True):
            st.markdown('<div class="sc-section-kicker">Model interpretation</div>', unsafe_allow_html=True)
            st.markdown("### Explainable AI")
            st.markdown("#### Feature Sensitivity Analysis")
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

        st.markdown("#### Feature sensitivity results")

        st.dataframe(
            explanation[
                ["Feature", "Input Value", "Impact", "Importance"]
            ],
            use_container_width=True,
            hide_index=True
        )

        st.markdown("#### Feature importance")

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
        st.caption("Bar color reflects sensitivity direction: green is positive, terracotta is negative. Feature impact represents model sensitivity, not causal attribution.")

        st.markdown("#### Understanding the explanation")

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

        with st.container(border=True):
            st.markdown('<div class="sc-section-kicker">Knowledge layer</div>', unsafe_allow_html=True)
            st.markdown("### Soil-Crop Knowledge Graph")
            st.caption("Explore observed soil and weather relationships associated with the recommended crop.")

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

            st.markdown("#### Farmer condition comparison")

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

            st.markdown("#### Visual soil-crop knowledge graph")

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
                    figsize=(11, 7),
                    dpi=150
                )
                fig.patch.set_facecolor("#ffffff")
                ax.set_facecolor("#ffffff")

                # Draw relationships
                nx.draw_networkx_edges(
                    crop_graph,
                    positions,
                    arrows=True,
                    arrowstyle="-|>",
                    arrowsize=11,
                    width=1.5,
                    edge_color="#A7C2AD",
                    alpha=0.9,
                    ax=ax
                )

                # Draw factor boxes
                for node in factor_nodes:

                    x, y = positions[node]

                    ax.text(
                        x, y,
                        node,
                        fontsize=9,
                        fontweight="bold",
                        ha="center",
                        va="center",
                        color="#244536",
                        bbox=dict(
                            boxstyle="round,pad=0.68,rounding_size=0.20",
                            facecolor="#EDF6EF",
                            edgecolor="#B9D4BF",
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
                            facecolor="#14532D",
                            edgecolor="#14532D",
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
    "FasalMitra | Your Farming Companion for Smarter Crop Choices."
)
