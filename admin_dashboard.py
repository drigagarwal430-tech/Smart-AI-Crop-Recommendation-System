"""Local administrator UI for reviewing FasalMitra farming-zone requests."""
import hmac
import os
import pandas as pd
import streamlit as st

from modules.area_management import list_zones, update_zone, set_zone_status
from modules.ui_theme import inject_theme, status_badge

st.set_page_config(page_title="FasalMitra — Area Administration", page_icon="🌱", layout="wide")
inject_theme("""
.admin-login-wrap { max-width: 620px; margin: 4rem auto; }
.admin-header { background:#14532D;border-radius:18px;padding:24px 28px;margin-bottom:18px;color:#FFFFFF; }
.admin-header h1 { color:#FFFFFF !important;margin:.25rem 0 .35rem; }
.admin-header p { color:#DCEADF !important;margin:0; }
.admin-kicker { color:#BFD9C6;font-size:.76rem;font-weight:800;letter-spacing:.12em;text-transform:uppercase; }
""")

with st.sidebar:
    st.markdown("## 🌱 FasalMitra")
    st.caption("Your Farming Companion for Smarter Crop Choices.")
    st.divider()
    st.caption("Area Administration")


def render_footer():
    st.divider()
    st.caption("FasalMitra | Your Farming Companion for Smarter Crop Choices.")


admin_password = os.environ.get("ADMIN_PASSWORD")
if not admin_password:
    st.error("Admin dashboard is locked. Set ADMIN_PASSWORD in the PowerShell session before launching this page.")
    render_footer()
    st.stop()

if not st.session_state.get("admin_authenticated"):
    st.markdown(
        '<div class="admin-login-wrap"><div class="admin-header">'
        '<div class="admin-kicker">FasalMitra</div><h1>Area Administration</h1>'
        '<p>Secure administrator access</p></div></div>',
        unsafe_allow_html=True,
    )
    login_col1, login_col2, login_col3 = st.columns([1, 2, 1])
    with login_col2:
        with st.container(border=True):
            st.markdown("#### Administrator sign in")
            st.caption("Enter the configured dashboard password.")
            with st.form("admin_login"):
                entered = st.text_input("Administrator password", type="password")
                login = st.form_submit_button("Sign in", use_container_width=True)
            if login:
                if hmac.compare_digest(entered, admin_password):
                    st.session_state.admin_authenticated = True
                    st.rerun()
                st.error("Incorrect administrator password.")
    render_footer()
    st.stop()

success_message = st.session_state.pop("admin_success_message", None)
if success_message:
    st.success(success_message)

header_left, header_right = st.columns([4, 1])
with header_left:
    st.markdown(
        '<div class="admin-header"><div class="admin-kicker">Administration</div>'
        '<h1>FasalMitra — Area Administration</h1><p>Farming zone management and verification</p></div>',
        unsafe_allow_html=True,
    )
with header_right:
    if st.button("Sign out", use_container_width=True):
        st.session_state.admin_authenticated = False
        st.rerun()

try:
    with st.container(border=True):
        st.markdown("#### Search farming zones")
        search = st.text_input("Search by zone name, locality, or district", placeholder="Enter a zone or locality")
    zones = list_zones(include_inactive=True, search=search or None)
except Exception as exc:
    st.error(f"Could not load areas from MySQL: {exc}")
    st.stop()

if not zones:
    st.info("No farming areas match the current search.")
    render_footer()
    st.stop()

zone_count = len(zones)
pending_count = sum(1 for z in zones if z["status"] == "Pending")
verified_count = sum(1 for z in zones if z["status"] == "Verified")
inactive_count = sum(1 for z in zones if z["status"] == "Inactive")

count_col1, count_col2, count_col3, count_col4 = st.columns(4)
for column, (label, value) in zip(
    (count_col1, count_col2, count_col3, count_col4),
    (("All areas", zone_count), ("Pending", pending_count), ("Verified", verified_count), ("Inactive", inactive_count)),
):
    with column:
        st.markdown(
            f'<div class="sc-card"><div class="sc-card-label">{label}</div><div class="sc-card-value">{value}</div></div>',
            unsafe_allow_html=True,
        )

with st.container(border=True):
    st.markdown("#### Registered farming areas")
    st.dataframe(pd.DataFrame([{
        "Zone ID": z["zone_id"], "State": z["state_name"], "District": z["district_name"],
        "Locality": z["locality_name"], "Farming zone": z["zone_name"],
        "Coordinates": f"{z['latitude']}, {z['longitude']}", "Status": z["status"]
    } for z in zones]), hide_index=True, use_container_width=True)

pending = [z for z in zones if z["status"] == "Pending"]
st.markdown("#### Pending requests")
if pending:
    st.info(f"{len(pending)} pending request(s). Verify only after confirming cultivated land and suitable soil-sampling locations.")
else:
    st.caption("There are no pending requests matching the current search.")

labels = {f"#{z['zone_id']} — {z['zone_name']} / {z['locality_name']} ({z['status']})": z for z in zones}
with st.container(border=True):
    st.markdown("#### Area details and editing")
    selected_label = st.selectbox("Select an area to review or edit", list(labels))
    zone = labels[selected_label]
    st.markdown(status_badge(zone["status"]), unsafe_allow_html=True)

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
        save = st.form_submit_button("Save area changes", use_container_width=True)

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

render_footer()
