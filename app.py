import streamlit as st

st.set_page_config(page_title="Roadway Formula Calculator", page_icon="🧮", layout="wide")

# -----------------------------
# Helper functions
# -----------------------------
def to_float(value, default=0.0):
    try:
        return float(value)
    except Exception:
        return default


def round_safe(value, digits=2):
    try:
        return round(float(value), digits)
    except Exception:
        return 0.0


def sq_yards(length_ft, width_ft):
    return (length_ft * width_ft) / 9


def tons_from_pounds(total_pounds):
    return total_pounds / 2000


SURVEY_DEPTHS = {
    '1"': 0.08,
    '2"': 0.17,
    '3"': 0.25,
    '4"': 0.33,
    '5"': 0.42,
    '6"': 0.50,
    '7"': 0.58,
    '8"': 0.67,
    '9"': 0.75,
    '10"': 0.83,
    '11"': 0.92,
    '12"': 1.00,
}

LIQUID_RATES = {
    'Prime (.15)': 0.15,
    'Prime (.20)': 0.20,
    'Chip Seal (.30)': 0.30,
    'Fog Seal (.20)': 0.20,
    'Custom': None,
}

ROCK_OPTIONS = {
    'Grade 3 (90 lbs / sq yd)': 90,
    'Grade 4 (110 lbs / sq yd)': 110,
    'Grade 5 (125 lbs / sq yd)': 125,
}

ASPHALT_THICKNESS_POUNDS = {
    '1 inch': 110,
    '2 inches': 220,
    '3 inches': 330,
    'Custom lbs / sq yd': None,
}


# -----------------------------
# Header
# -----------------------------
st.title("Roadway Formula Calculator")
st.caption("Streamlit app for asphalt, liquid asphalt, base material, concrete, seal coat materials, and survey depth conversions.")

with st.expander("Formula reference", expanded=False):
    st.markdown(
        """
**Asphalt Pavements**  
Length × Width = Sq Ft  
Sq Ft ÷ 9 = Sq Yd  
Sq Yd × lbs-per-sq-yd ÷ 2000 = Tons

**Liquid Asphalt**  
Length × Width ÷ 9 × Rate = Gallons

**Base Materials**  
Length × Width × Depth × 1.29 ÷ 27 × 1.35 = Tons

**Concrete**  
Depth × Width × Length ÷ 27 = Cubic Yards

**Seal Coat Emulsion**  
Length × Width ÷ 9 × Rate = Gallons

**Seal Coat Rock**  
Length × Width ÷ 9 = Sq Yds  
Sq Yds × selected rock rate ÷ 2000 × 1.27 = Tons

**Handling Adjustment**  
Final total × 1.05
        """
    )

calc_type = st.sidebar.radio(
    "Choose calculator",
    [
        "Asphalt Pavement",
        "Liquid Asphalt",
        "Base Material",
        "Concrete",
        "Seal Coat Materials",
        "Survey Increments",
    ],
)

st.sidebar.markdown("---")
apply_handling = st.sidebar.checkbox("Add 5% handling/waste", value=False)


# -----------------------------
# Asphalt Pavement
# -----------------------------
if calc_type == "Asphalt Pavement":
    st.subheader("Asphalt Pavement Calculator")

    c1, c2 = st.columns(2)
    with c1:
        length_ft = st.number_input("Length (ft)", min_value=0.0, step=1.0)
        width_ft = st.number_input("Width (ft)", min_value=0.0, step=1.0)
    with c2:
        thickness_choice = st.selectbox("Thickness / lbs per sq yd", list(ASPHALT_THICKNESS_POUNDS.keys()))
        if thickness_choice == "Custom lbs / sq yd":
            lbs_per_sq_yd = st.number_input("Custom lbs per sq yd", min_value=0.0, step=1.0)
        else:
            lbs_per_sq_yd = ASPHALT_THICKNESS_POUNDS[thickness_choice]

    sf = length_ft * width_ft
    sy = sq_yards(length_ft, width_ft)
    total_pounds = sy * lbs_per_sq_yd
    total_tons = tons_from_pounds(total_pounds)
    adjusted_tons = total_tons * 1.05 if apply_handling else total_tons

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Square Feet", f"{round_safe(sf, 2):,.2f}")
    m2.metric("Square Yards", f"{round_safe(sy, 2):,.2f}")
    m3.metric("Pounds", f"{round_safe(total_pounds, 2):,.2f}")
    m4.metric("Tons", f"{round_safe(adjusted_tons, 2):,.2f}")

    st.code(
        f"({length_ft} × {width_ft}) ÷ 9 × {lbs_per_sq_yd} ÷ 2000 = {round_safe(total_tons, 4)} tons"
    )


# -----------------------------
# Liquid Asphalt
# -----------------------------
elif calc_type == "Liquid Asphalt":
    st.subheader("Liquid Asphalt Calculator")

    c1, c2 = st.columns(2)
    with c1:
        length_ft = st.number_input("Length (ft)", min_value=0.0, step=1.0, key="liq_len")
        width_ft = st.number_input("Width (ft)", min_value=0.0, step=1.0, key="liq_wid")
    with c2:
        rate_label = st.selectbox("Application rate", list(LIQUID_RATES.keys()))
        if rate_label == "Custom":
            rate = st.number_input("Custom rate", min_value=0.0, step=0.01, format="%.2f")
        else:
            rate = LIQUID_RATES[rate_label]

    sy = sq_yards(length_ft, width_ft)
    gallons = sy * rate
    adjusted_gallons = gallons * 1.05 if apply_handling else gallons

    m1, m2, m3 = st.columns(3)
    m1.metric("Square Yards", f"{round_safe(sy, 2):,.2f}")
    m2.metric("Rate", f"{round_safe(rate, 3):.3f}")
    m3.metric("Gallons", f"{round_safe(adjusted_gallons, 2):,.2f}")

    st.code(
        f"({length_ft} × {width_ft}) ÷ 9 × {rate} = {round_safe(gallons, 4)} gallons"
    )


# -----------------------------
# Base Material
# -----------------------------
elif calc_type == "Base Material":
    st.subheader("Base Material Calculator")

    c1, c2, c3 = st.columns(3)
    with c1:
        length_ft = st.number_input("Length (ft)", min_value=0.0, step=1.0, key="base_len")
    with c2:
        width_ft = st.number_input("Width (ft)", min_value=0.0, step=1.0, key="base_wid")
    with c3:
        depth_mode = st.radio("Depth input", ["Inches", "Decimal feet"], horizontal=True)
        if depth_mode == "Inches":
            depth_inches = st.number_input("Depth (inches)", min_value=0.0, step=0.5)
            depth = depth_inches / 12
        else:
            depth = st.number_input("Depth (decimal feet)", min_value=0.0, step=0.01, format="%.2f")

    cubic_feet = length_ft * width_ft * depth
    base_tons = ((length_ft * width_ft * depth * 1.29) / 27) * 1.35
    adjusted_tons = base_tons * 1.05 if apply_handling else base_tons

    m1, m2, m3 = st.columns(3)
    m1.metric("Volume (cu ft)", f"{round_safe(cubic_feet, 2):,.2f}")
    m2.metric("Depth Used (ft)", f"{round_safe(depth, 4):,.4f}")
    m3.metric("Tons", f"{round_safe(adjusted_tons, 2):,.2f}")

    st.code(
        f"({length_ft} × {width_ft} × {round_safe(depth, 4)} × 1.29 ÷ 27 × 1.35) = {round_safe(base_tons, 4)} tons"
    )
    st.caption('Note: your formula sheet says to convert depth from inches to tenths/field decimals in examples, but this calculator uses actual feet conversion from inches ÷ 12 for consistency unless you directly enter decimal feet.')


# -----------------------------
# Concrete
# -----------------------------
elif calc_type == "Concrete":
    st.subheader("Concrete Calculator")

    c1, c2, c3 = st.columns(3)
    with c1:
        length_ft = st.number_input("Length (ft)", min_value=0.0, step=1.0, key="conc_len")
    with c2:
        width_ft = st.number_input("Width (ft)", min_value=0.0, step=1.0, key="conc_wid")
    with c3:
        depth_mode = st.radio("Depth input", ["Feet", "Inches"], horizontal=True, key="conc_depth_mode")
        if depth_mode == "Feet":
            depth_ft = st.number_input("Depth (ft)", min_value=0.0, step=0.1, format="%.2f")
        else:
            depth_inches = st.number_input("Depth (inches)", min_value=0.0, step=0.5, key="conc_in")
            depth_ft = depth_inches / 12

    cubic_feet = length_ft * width_ft * depth_ft
    cubic_yards = cubic_feet / 27
    adjusted_cy = cubic_yards * 1.05 if apply_handling else cubic_yards

    m1, m2, m3 = st.columns(3)
    m1.metric("Cubic Feet", f"{round_safe(cubic_feet, 2):,.2f}")
    m2.metric("Cubic Yards", f"{round_safe(adjusted_cy, 2):,.2f}")
    m3.metric("Depth Used (ft)", f"{round_safe(depth_ft, 4):,.4f}")

    st.code(
        f"({round_safe(depth_ft, 4)} × {width_ft} × {length_ft}) ÷ 27 = {round_safe(cubic_yards, 4)} cubic yards"
    )


# -----------------------------
# Seal Coat Materials
# -----------------------------
elif calc_type == "Seal Coat Materials":
    st.subheader("Seal Coat Materials Calculator")

    length_ft = st.number_input("Length (ft)", min_value=0.0, step=1.0, key="seal_len")
    width_ft = st.number_input("Width (ft)", min_value=0.0, step=1.0, key="seal_wid")

    sy = sq_yards(length_ft, width_ft)

    st.markdown("### Asphalt Emulsion")
    e1, e2 = st.columns(2)
    with e1:
        emulsion_rate_label = st.selectbox("Emulsion rate", ["0.30", "Custom"], key="emulsion_rate")
        if emulsion_rate_label == "Custom":
            emulsion_rate = st.number_input("Custom emulsion rate", min_value=0.0, step=0.01, format="%.2f")
        else:
            emulsion_rate = 0.30
    with e2:
        emulsion_type = st.selectbox("Emulsion type", ["CRS-2P (8.42 lbs/gal)", "CSS-1H (8.57 lbs/gal)"])
        emulsion_weight = 8.42 if "CRS-2P" in emulsion_type else 8.57

    gallons = sy * emulsion_rate
    gallons_adj = gallons * 1.05 if apply_handling else gallons
    emulsion_total_weight = gallons_adj * emulsion_weight

    a1, a2, a3 = st.columns(3)
    a1.metric("Square Yards", f"{round_safe(sy, 2):,.2f}")
    a2.metric("Gallons", f"{round_safe(gallons_adj, 2):,.2f}")
    a3.metric("Approx Emulsion Weight (lbs)", f"{round_safe(emulsion_total_weight, 2):,.2f}")

    st.markdown("### Rock")
    rock_label = st.selectbox("Rock grade", list(ROCK_OPTIONS.keys()))
    rock_lbs_per_sq_yd = ROCK_OPTIONS[rock_label]
    rock_pounds = sy * rock_lbs_per_sq_yd
    rock_tons = tons_from_pounds(rock_pounds) * 1.27
    rock_tons_adj = rock_tons * 1.05 if apply_handling else rock_tons

    r1, r2, r3 = st.columns(3)
    r1.metric("Rock lbs / sq yd", f"{rock_lbs_per_sq_yd}")
    r2.metric("Rock Weight (lbs)", f"{round_safe(rock_pounds, 2):,.2f}")
    r3.metric("Rock Tons", f"{round_safe(rock_tons_adj, 2):,.2f}")

    st.code(
        f"Rock: ({length_ft} × {width_ft}) ÷ 9 × {rock_lbs_per_sq_yd} ÷ 2000 × 1.27 = {round_safe(rock_tons, 4)} tons"
    )


# -----------------------------
# Survey Increments
# -----------------------------
else:
    st.subheader("Survey Increment Converter")

    c1, c2 = st.columns(2)
    with c1:
        inch_choice = st.selectbox("Select inch value", list(SURVEY_DEPTHS.keys()))
        st.metric("Decimal Equivalent", f"{SURVEY_DEPTHS[inch_choice]:.2f}")
    with c2:
        typed_inches = st.number_input("Manual inches", min_value=0.0, max_value=12.0, step=0.125, format="%.3f")
        decimal_feet = typed_inches / 12
        st.metric("Manual Conversion to Feet", f"{decimal_feet:.4f}")

    st.markdown("### Quick reference")
    ref_cols = st.columns(4)
    items = list(SURVEY_DEPTHS.items())
    for idx, (k, v) in enumerate(items):
        with ref_cols[idx % 4]:
            st.write(f"**{k}** = {v:.2f}")

st.markdown("---")
st.caption("Built from your uploaded roadway formula sheet.")
