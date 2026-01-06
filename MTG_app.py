# app.py
# Mosaic Tutoring Group — Streamlit dashboard in a “Power BI-like” card aesthetic
# Folder structure expected:
#   your_project/
#     app.py
#     data/
#       student_growth_summary.csv
#       Market_Data_Final.csv
#       Qual_Data_Dashboard.csv
#       Support_Long_Dashboard.csv
#
# Run:
#   streamlit run app.py

import streamlit as st
import pandas as pd
import altair as alt
from pathlib import Path

st.markdown(
    """
    <link href="https://fonts.googleapis.com/css2?family=Playfair+Display:wght@600;700;800&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
    """,
    unsafe_allow_html=True
)



KPI_GREEN = "#2bd97c"
# ----------------------------
# Page configst
# ----------------------------
st.set_page_config(
    page_title="Mosaic Tutoring Group Dashboard",
    layout="wide",
)

# ----------------------------
# Styling (Power BI / modern cards)
# ----------------------------

# ----------------------------
# Power BI–style DARK THEME + KPI CARDS
# ----------------------------
st.markdown("""
<style>
/* ===== App background ===== */
.stApp {
    background: #0b0f14;
    color: #e5e7eb;
}

/* ===== Layout spacing (prevents KPI cutoff) ===== */
.block-container {
    padding-top: 3.0rem !important;
    padding-bottom: 3.0rem !important;
}

/* ===== Typography: match Mosaic Tutoring Group website ===== */

/* Headings = Playfair Display */
            
h1, h2, h3, h4 {
    font-family: 'Playfair Display', serif;
    font-weight: 700;
}

/* Body, tables, filters = Inter (readability) */
body, p, div, span, label, table, th, td {
    font-family: 'Inter', sans-serif;
}


/* ===== Generic card ===== */
.mtg-card {
    background: #111827;
    border: 1px solid rgba(255,255,255,0.06);
    border-radius: 18px;
    padding: 18px 20px;
    box-shadow: 0 10px 30px rgba(0,0,0,0.6);
}

/* ===== Card title ===== */
.mtg-card-title {
    font-size: 1.05rem;
    font-weight: 800;
    color: #f9fafb;
    margin-bottom: 4px;
}
.mtg-card-subtitle {
    font-size: 0.9rem;
    color: #9ca3af;
    margin-bottom: 12px;
}

/* ===== KPI cards (UNIFIED GREEN) ===== */
.mtg-kpi {
    border-radius: 18px;
    padding: 18px 20px;
    min-height: 120px;
    box-shadow: 0 12px 32px rgba(0,0,0,0.65);
    color: #052e1c;
    background: linear-gradient(
        135deg,
        #2bd97c 0%,
        #34d399 45%,
        #22c55e 100%
    );
    display: flex;
    flex-direction: column;
    justify-content: space-between;
}

.mtg-kpi-top {
    display: flex;
    align-items: center;
    justify-content: space-between;
}

.mtg-kpi-label {
    font-size: 0.85rem;
    font-weight: 700;
    opacity: 0.85;
}

.mtg-kpi-icon {
    font-size: 1.25rem;
    opacity: 0.9;
}

.mtg-kpi-value {
    font-size: 1.7rem;
    font-weight: 900;
    margin-top: 6px;
    line-height: 1.1;
}

.mtg-kpi-note {
    font-size: 0.85rem;
    opacity: 0.85;
    margin-top: 6px;
}

/* ===== Tabs (dark Power BI feel) ===== */
div[data-baseweb="tab-list"] {
    gap: 10px;
}
div[data-baseweb="tab-list"] button {
    background: #111827;
    border-radius: 12px;
    border: 1px solid rgba(255,255,255,0.08);
    color: #e5e7eb;
}
div[data-baseweb="tab-list"] button[aria-selected="true"] {
    background: #1f2937;
}

/* ===== DataFrame dark polish ===== */
div[data-testid="stDataFrame"] {
    background: #020617;
    border-radius: 14px;
}
</style>
""", unsafe_allow_html=True)


def kpi_card(label: str, value: str, note: str = "", icon: str = ""):
    note_html = f'<div class="mtg-kpi-note">{note}</div>' if note else ""
    st.markdown(f"""
    <div class="mtg-kpi">
        <div class="mtg-kpi-top">
            <div class="mtg-kpi-label">{label}</div>
            <div class="mtg-kpi-icon">{icon}</div>
        </div>
        <div class="mtg-kpi-value">{value}</div>
        {note_html}
    </div>
    """, unsafe_allow_html=True)



def card_open(title: str, subtitle: str = ""):
    subtitle_html = f'<div class="mtg-card-subtitle">{subtitle}</div>' if subtitle else ""
    st.markdown(
        f"""
<div class="mtg-card">
  <div class="mtg-card-title">{title}</div>
  {subtitle_html}
""",
        unsafe_allow_html=True,
    )

def card_close():
    st.markdown("</div>", unsafe_allow_html=True)

# ----------------------------
# Data loading
# ----------------------------
BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"

@st.cache_data
def load_csv(filename: str) -> pd.DataFrame:
    return pd.read_csv(DATA_DIR / filename)

students = load_csv("student_growth_summary.csv")
market = load_csv("Market_Data_Final.csv")
qual = load_csv("Qual_Data_Dashboard.csv")
support = load_csv("Support_Long_Dashboard.csv")

# ----------------------------
# Global KPIs (top band)
# ----------------------------
# Safeguards for expected columns
for col in ["absolute_gain", "attendance_pct", "student_id"]:
    if col not in students.columns:
        st.error(f"Missing column in student_growth_summary.csv: '{col}'")
        st.stop()

avg_gain = float(pd.to_numeric(students["absolute_gain"], errors="coerce").mean())
med_gain = float(pd.to_numeric(students["absolute_gain"], errors="coerce").median())
avg_att = float(pd.to_numeric(students["attendance_pct"], errors="coerce").mean() * 100.0)
n_students = int(students["student_id"].nunique())

# Market prep for Mosaic cost/hour
mkt = market.copy()
for c in ["avg_program_cost", "hours_included"]:
    if c in mkt.columns:
        mkt[c] = pd.to_numeric(mkt[c], errors="coerce")

if "cost_per_hour" not in mkt.columns and {"avg_program_cost", "hours_included"} <= set(mkt.columns):
    mkt["cost_per_hour"] = mkt["avg_program_cost"] / mkt["hours_included"]
if "cost_per_hour" in mkt.columns:
    mkt["cost_per_hour"] = pd.to_numeric(mkt["cost_per_hour"], errors="coerce")

mosaic_row = mkt[mkt.get("company", "").eq("Mosaic Tutoring Group")] if "company" in mkt.columns else pd.DataFrame()
mosaic_cph = None
if not mosaic_row.empty and "cost_per_hour" in mosaic_row.columns:
    mosaic_row = mosaic_row.dropna(subset=["cost_per_hour"])
    if not mosaic_row.empty:
        mosaic_cph = float(mosaic_row["cost_per_hour"].iloc[0])

best_cph = None
if "cost_per_hour" in mkt.columns:
    best_cph = float(mkt["cost_per_hour"].min(skipna=True)) if pd.notna(mkt["cost_per_hour"].min(skipna=True)) else None

# ----------------------------
# Header area (Power BI vibe)
# ----------------------------
left, right = st.columns([0.45, 0.55], gap="large")

st.markdown("<div style='height: 10px'></div>", unsafe_allow_html=True)

with left:
    st.markdown(
        """
# Mosaic Tutoring Group
A dynamic overview of student growth, program value, and market comparisons for students in Mosaic Tutoring Group programming for 2025.
""".strip()
    )

with right:
    # Top KPI ribbon (all next to each other)
    k1, k2, k3, k4 = st.columns(4, gap="small")
    with k1:
        kpi_card("Average SAT Score Gain", f"{avg_gain:.1f}", note="")
    with k2:
        kpi_card("Median SAT Score Gain", f"{med_gain:.1f}", note="")
    with k3:
        kpi_card("Average Attendance", f"{avg_att:.1f}%", note="")
    with k4:
        kpi_card("Mosaic Price/Hour", "$25.00", note="")

st.markdown("")  # spacer

# ----------------------------
# Tabs (no pages)
# ----------------------------
tab_growth, tab_qual, tab_cost = st.tabs(["Student Growth", "Qualitative Outcomes", "Cost Comparison"])


def vspace(px: int = 24):
    st.markdown(f"<div style='height:{px}px'></div>", unsafe_allow_html=True)


# ============================
# TAB 1: Student Growth
# ============================
PRE_GREEN  = "#14532d"   # deep forest green (very dark)
POST_GREEN = "#22c55e"   # vivid KPI green

with tab_growth:
    # Two charts side-by-side (left/right) inside cards
    cL, cR = st.columns(2, gap="large")

    # Pre vs Post grouped bars (Altair) — enforce ordering
    # Expected student columns: student_id, pre_SAT_tot, post_SAT_tot
    if not {"pre_SAT_tot", "post_SAT_tot"} <= set(students.columns):
        # fall back to any close matches
        st.warning("Expected columns 'pre_SAT_tot' and 'post_SAT_tot' not found. Update your CSV headers.")
    else:
        pre_post_long = students.melt(
            id_vars="student_id",
            value_vars=["pre_SAT_tot", "post_SAT_tot"],
            var_name="test_type",
            value_name="sat_score",
        )

        pre_post_long["test_type"] = pre_post_long["test_type"].replace(
            {"pre_SAT_tot": "Pre SAT", "post_SAT_tot": "Post SAT"}
        )

        prepost_chart = (
            alt.Chart(pre_post_long)
            .mark_bar()
            .encode(
                x=alt.X("student_id:N", title="Student"),
                xOffset=alt.XOffset(
                    "test_type:N",
                    sort=["Pre SAT", "Post SAT"]
                ),
                y=alt.Y("sat_score:Q", title="SAT Score"),
                color=alt.Color(
                    "test_type:N",
                    scale=alt.Scale(
                        domain=["Pre SAT", "Post SAT"],
                        range=["#34d399", "#22c55e"]
                    ),
                    legend=None
                ),
                tooltip=[
                    "student_id",
                    "test_type",
                    "sat_score"
                ],
            )
            .properties(height=330)
            .configure_view(strokeOpacity=0)
        )



        with cL:
            card_open(
                "Pre vs Post SAT Scores",
                "Compare baseline to post-program totals by student",
            )

            vspace(28)  # ← spacing between text and chart

            st.altair_chart(prepost_chart, use_container_width=True)
            card_close()


    # Gains chart (Altair — looks cleaner than st.bar_chart)
    gain_df = students[["student_id", "absolute_gain"]].copy()
    gain_df["absolute_gain"] = pd.to_numeric(gain_df["absolute_gain"], errors="coerce")

    gain_chart = (
        alt.Chart(gain_df.dropna(subset=["absolute_gain"]))
        .mark_bar(color=KPI_GREEN)
        .encode(
            x=alt.X("student_id:N", title="Student"),
            y=alt.Y("absolute_gain:Q", title="Absolute Gain"),
            tooltip=["student_id", "absolute_gain"],
        )
        .properties(height=330)
        .configure_view(strokeOpacity=0)
    )


    with cR:
        card_open(
            "SAT Score Gains",
            "Absolute gain per student (post - pre)",
        )

        vspace(28)  # ← same spacing for consistency

        st.altair_chart(gain_chart, use_container_width=True)
        card_close()


    st.caption("Illustrative sample based on students with complete pre- and post-SAT data.")

    with st.expander("View underlying student data"):
        st.dataframe(students, use_container_width=True, hide_index=True)

# ============================
# TAB 2: Qualitative Outcomes
# ============================
with tab_qual:
    topL, topR = st.columns([0.45, 0.55], gap="large")

    with topL:
        card_open("Qualitative Outcomes (Case Studies)", "Explore outcomes by student, type, and tier")
        # Filters (in-card)
        student_ids = sorted(qual["student_id"].dropna().unique()) if "student_id" in qual.columns else []
        if not student_ids:
            st.info("No student_id values found in Qual_Data_Dashboard.csv.")
            card_close()
            st.stop()

        selected_student = st.selectbox("Student", student_ids)

        outcome_types = sorted(qual["outcome_type"].dropna().unique()) if "outcome_type" in qual.columns else []
        selected_types = st.multiselect("Outcome type", outcome_types, default=outcome_types)

        tiers = sorted(qual["outcome_tier"].dropna().unique()) if "outcome_tier" in qual.columns else []
        selected_tiers = st.multiselect("Tier", tiers, default=tiers)
        card_close()

    # Filtered dataset
    q = qual.copy()
    if "decision_year" in q.columns:
        q["decision_year_num"] = pd.to_numeric(q["decision_year"], errors="coerce")
    else:
        q["decision_year_num"] = pd.NA

    q = q[
        (q["student_id"] == selected_student)
        & (q["outcome_type"].isin(selected_types))
        & (q["outcome_tier"].isin(selected_tiers))
    ].sort_values(["decision_year_num", "outcome_type", "outcome_name"], na_position="last")

    with topR:
        card_open(f"Student {selected_student}", "Profile view (interactive)")
        if q.empty:
            st.info("No outcomes match your current filters.")
            card_close()
        else:
            context = q.iloc[0].get("starting_context", "")
            support_text = q.iloc[0].get("mosaic_support", "")

            # --- SPACING: header -> KPI row ---
            vspace(28)  # same vibe as your chart spacing

            kA, kB, kC = st.columns(3, gap="small")
            with kA:
                kpi_card("Outcomes", f"{len(q)}")
            with kB:
                kpi_card("Outcome Types", f"{q['outcome_type'].nunique()}")
            with kC:
                years = int(q["decision_year_num"].nunique()) if "decision_year_num" in q.columns else 0
                kpi_card("Years Covered", f"{years}")

            # --- SPACING: kpis --> selector row ---
            vspace(28)  # same vibe as yssour chart spacing
            t1, t2, t3 = st.tabs(["Outcomes", "Mosaic Support", "Starting Context"])

            # --- SPACING: selector row --> database ---

            vspace(28)  # same vibe as your chart spacing

            with t1:
                st.dataframe(
                    q[["decision_year", "outcome_type", "outcome_name", "outcome_tier", "outcome_notes"]],
                    use_container_width=True,
                    hide_index=True,
                )
            with t2:
                st.write(support_text if isinstance(support_text, str) and support_text.strip() else "—")

                # Optional structured support breakdown
                if {"student_id", "support_type"} <= set(support.columns):
                    s = support[support["student_id"] == selected_student].copy()
                    if not s.empty:
                        st.markdown("**Support components (structured)**")
                        keep = [c for c in ["support_type", "outcome_type", "outcome_name", "decision_year", "outcome_tier"] if c in s.columns]
                        st.dataframe(
                            s[keep].sort_values([c for c in ["decision_year", "support_type"] if c in keep]),
                            use_container_width=True,
                            hide_index=True,
                        )
            with t3:
                st.write(context if isinstance(context, str) and context.strip() else "—")

            card_close()

# ============================
# TAB 3: Cost Comparison
# ============================
with tab_cost:
    # Filter bar + KPI quick comps in one row, then chart + table in cards
    st.markdown("")

    headerL, headerR = st.columns([0.5, 0.5], gap="large")
    with headerL:
        st.markdown("## Cost Comparison vs National Providers")
        st.caption("Pricing based on publicly advertised packages. Actual pricing may vary by location and package.")

    # Filter
    if "company" not in market.columns:
        st.error("Market_Data_Final.csv must include a 'company' column.")
        st.stop()

    company_list = sorted(market["company"].dropna().unique())
    selected_companies = st.multiselect("Companies", company_list, default=company_list)

    m = market[market["company"].isin(selected_companies)].copy()
    if m.empty:
        st.info("No companies match your selection.")
        st.stop()

    # Prep numerics
    for col in ["avg_program_cost", "hours_included"]:
        if col in m.columns:
            m[col] = pd.to_numeric(m[col], errors="coerce")

    if "cost_per_hour" not in m.columns and {"avg_program_cost", "hours_included"} <= set(m.columns):
        m["cost_per_hour"] = m["avg_program_cost"] / m["hours_included"]
    if "cost_per_hour" in m.columns:
        m["cost_per_hour"] = pd.to_numeric(m["cost_per_hour"], errors="coerce")

    m = m.dropna(subset=[c for c in ["avg_program_cost", "hours_included", "cost_per_hour"] if c in m.columns])
    if m.empty:
        st.info("Selected companies do not have valid numeric pricing/hour data.")
        st.stop()

    m["cost_per_hour"] = m["cost_per_hour"].round(2)
    m["is_mosaic"] = m["company"].eq("Mosaic Tutoring Group")

    # Quick comps at top (PowerBI tile feel)
    best_cph_row = m.loc[m["cost_per_hour"].idxmin()]
    most_hours_row = m.loc[m["hours_included"].idxmax()] if "hours_included" in m.columns else None
    lowest_cost_row = m.loc[m["avg_program_cost"].idxmin()] if "avg_program_cost" in m.columns else None

    q1, q2, q3, q4 = st.columns(4, gap="small")
    with q1:
        kpi_card("Lowest $/Hour", f"${best_cph_row['cost_per_hour']:.2f}", note=str(best_cph_row["company"]))
    with q2:
        if most_hours_row is not None and pd.notna(most_hours_row["hours_included"]):
            kpi_card("Most Hours", f"{most_hours_row['hours_included']:.0f}", note=str(most_hours_row["company"]))
        else:
            kpi_card("Most Hours", "—", note="")
    with q3:
        if lowest_cost_row is not None and pd.notna(lowest_cost_row["avg_program_cost"]):
            kpi_card("Lowest Total Cost", f"${lowest_cost_row['avg_program_cost']:.0f}", note=str(lowest_cost_row["company"]))
        else:
            kpi_card("Lowest Total Cost", "—", note="")
    with q4:
        mosaic_present = m["is_mosaic"].any()
        if mosaic_present:
            mosaic_val = float(m.loc[m["is_mosaic"], "cost_per_hour"].iloc[0])
            kpi_card("Mosaic $/Hour", f"${mosaic_val:.2f}", note="Highlighted on chart")
        else:
            kpi_card("Mosaic $/Hour", "—", note="Add Mosaic row")

    # Scatter + Table cards
    sL, sR = st.columns([0.58, 0.42], gap="large")

    with sL:
        scatter = (
        alt.Chart(m)
        .mark_circle(opacity=0.9)
        .encode(
            x=alt.X("avg_program_cost:Q", title="Average Program Cost ($)"),
            y=alt.Y("hours_included:Q", title="Hours Included"),
            size=alt.Size("cost_per_hour:Q", title="Cost per Hour ($)", legend=None),
            color=alt.Color(
                "is_mosaic:N",
                scale=alt.Scale(
                    domain=[False, True],
                    range=["#34d399", "#ef4444"]  # green, red
                ),
                legend=None
            ),

            tooltip=[
                alt.Tooltip("company:N", title="Company"),
                alt.Tooltip("avg_program_cost:Q", title="Cost ($)"),
                alt.Tooltip("hours_included:Q", title="Hours"),
                alt.Tooltip("cost_per_hour:Q", title="Cost/Hour ($)"),
                alt.Tooltip("financial_strain:N", title="Financial strain"),
            ],
        )
        .properties(height=360)
    )

    labels = (
        alt.Chart(m[m["is_mosaic"]])
        .mark_text(align="left", dx=8, dy=-8)
        .encode(
            x="avg_program_cost:Q",
            y="hours_included:Q",
            text="company:N",
        )
    )

    layered = (scatter + labels).configure_view(strokeOpacity=0)

    st.altair_chart(layered, use_container_width=True)


    with st.expander("Notes & assumptions"):
        st.markdown(
            """
- Prices are pulled from publicly advertised packages and may vary by region or promotions.
- “Hours included” reflects what the package explicitly states; providers describe hours differently.
- “Cost per hour” is computed as avg_program_cost / hours_included when not provided.
"""
        )
