"""Local administrator UI for reviewing SmartCrop farming-zone requests."""
import hmac
import os
import pandas as pd
import streamlit as st

from modules.area_management import list_zones, update_zone, set_zone_status

st.set_page_config(page_title="SmartCrop Area Admin", page_icon="🌱", layout="wide")
st.title("SmartCrop AI — Area Administration")
st.caption("Review submissions and maintain area records. Farmers use app.py; this dashboard is for administrators.")

admin_password = os.environ.get("ADMIN_PASSWORD")
if not admin_password:
    st.error("Admin dashboard is locked. Set ADMIN_PASSWORD in the PowerShell session before launching this page.")
    st.stop()

if not st.session_state.get("admin_authenticated"):
    with st.form("admin_login"):
        entered = st.text_input("Administrator password", type="password")
        login = st.form_submit_button("Sign in")
    if login:
        if hmac.compare_digest(entered, admin_password):
            st.session_state.admin_authenticated = True
            st.rerun()
        st.error("Incorrect administrator password.")
    st.stop()

success_message = st.session_state.pop("admin_success_message", None)
if success_message:
    st.success(success_message)

if st.button("Sign out"):
    st.session_state.admin_authenticated = False
    st.rerun()

try:
    search = st.text_input("Search zones by name, locality, or district")
    zones = list_zones(include_inactive=True, search=search or None)
except Exception as exc:
    st.error(f"Could not load areas from MySQL: {exc}")
    st.stop()

if not zones:
    st.info("No farming areas are registered yet.")
    st.stop()

st.subheader("Registered farming areas")
st.dataframe(pd.DataFrame([{
    "Zone ID": z["zone_id"], "State": z["state_name"], "District": z["district_name"],
    "Locality": z["locality_name"], "Farming zone": z["zone_name"],
    "Coordinates": f"{z['latitude']}, {z['longitude']}", "Status": z["status"]
} for z in zones]), hide_index=True, use_container_width=True)

pending = [z for z in zones if z["status"] == "Pending"]
st.subheader(f"Pending requests ({len(pending)})")
if pending:
    st.info("Verify only after confirming cultivated land and suitable soil-sampling locations.")
else:
    st.caption("There are no pending requests matching the current search.")

labels = {f"#{z['zone_id']} — {z['zone_name']} / {z['locality_name']} ({z['status']})": z for z in zones}
selected_label = st.selectbox("Select an area to review or edit", list(labels))
zone = labels[selected_label]

with st.form("edit_zone"):
    c1, c2 = st.columns(2)
    state = c1.text_input("State", value=zone["state_name"])
    district = c2.text_input("District", value=zone["district_name"])
    c3, c4 = st.columns(2)
    block = c3.text_input("Block/subdivision", value=zone["block_name"] or "")
    locality = c4.text_input("Locality/village", value=zone["locality_name"])
    name = st.text_input("Farming zone name", value=zone["zone_name"])
    c5, c6 = st.columns(2)
    latitude = c5.number_input("Latitude", value=float(zone["latitude"]), format="%.7f")
    longitude = c6.number_input("Longitude", value=float(zone["longitude"]), format="%.7f")
    coverage = st.text_input("Coverage description", value=zone.get("coverage_description") or "")
    notes = st.text_input("Remarks", value=zone.get("notes") or "")
    status = st.selectbox("Status", ["Pending", "Verified", "Inactive"], index=["Pending", "Verified", "Inactive"].index(zone["status"]))
    confirmed = st.checkbox("I confirmed this zone contains actual cultivated land and suitable sampling locations.")
    save = st.form_submit_button("Save area changes")

if save:
    try:
        if status == "Verified" and not confirmed and zone["status"] != "Verified":
            raise ValueError("Confirm land and sampling locations before verification.")
        update_zone(zone["zone_id"], name, state, district, block, locality, latitude, longitude,
                    coverage or None, notes or None)
        set_zone_status(zone["zone_id"], status)
        if status == "Verified":
            st.session_state["admin_success_message"] = f"{name} verified successfully."
        else:
            st.session_state["admin_success_message"] = (
                f"Area saved as {status}. Existing soil, weather, and recommendation history is preserved."
            )
        st.rerun()
    except Exception as exc:
        st.error(f"Could not save area: {exc}")
