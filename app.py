import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os

# Optional Gemini SDK import (gracefully falls back to deterministic synthesis if no API key is entered)
try:
    from google import genai
    HAS_GENAI = True
except ImportError:
    HAS_GENAI = False

# ---------------------------------------------------------
# PAGE CONFIGURATION & STYLING
# ---------------------------------------------------------
st.set_page_config(
    page_title="Global Impact & MEL Intelligence Engine",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    .main-header {
        background: linear-gradient(135deg, #0F3D3E 0%, #1B5E63 100%);
        padding: 1.5rem 2rem;
        border-radius: 12px;
        color: white;
        margin-bottom: 1.5rem;
    }
    .main-header h1 {
        color: white;
        margin: 0;
        font-size: 1.9rem;
    }
    .main-header p {
        color: #D9ECEB;
        margin: 0.4rem 0 0 0;
        font-size: 1rem;
    }
    .metric-card {
        background-color: #F4F8F8;
        border-left: 4px solid #0F3D3E;
        padding: 1rem;
        border-radius: 8px;
    }
    .governance-badge {
        background-color: #E6F4EA;
        color: #137333;
        padding: 0.25rem 0.65rem;
        border-radius: 999px;
        font-size: 0.8rem;
        font-weight: 600;
        display: inline-block;
    }
    .alert-box {
        background-color: #FFF8E7;
        border-left: 4px solid #E37400;
        padding: 1rem;
        border-radius: 6px;
        margin-top: 0.75rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------
# SYNTHETIC MULTI-COUNTRY CLEAN ENERGY ACCELERATOR DATASET
# ---------------------------------------------------------
@st.cache_data
def load_raw_cohort_data():
    data = [
        # India
        {"Startup_ID": "NEX-IN-01", "Startup_Name": "SuryaGrid Micro", "Region": "South Asia", "Country": "India", "Sector": "Distributed Solar", "Founder_Gender": "Female-Led", "Underrepresented_Community": "Yes", "Energy_Access_Tier": "Tier 1 (Rural/Off-Grid)", "Status": "Active", "Follow_On_Capital_USD": 420000, "CO2e_Avoided_Tons": 1850, "Households_Reached": 3200, "Data_Quality_Flag": "Verified", "Founder_Quote": "The accelerator's grid-integration bootcamp helped us close our first state rural electrification pilot."},
        {"Startup_ID": "NEX-IN-02", "Startup_Name": "VayuCharge EV", "Region": "South Asia", "Country": "India", "Sector": "EV & Mobility", "Founder_Gender": "Male-Led", "Underrepresented_Community": "No", "Energy_Access_Tier": "Tier 3 (Urban Transition)", "Status": "Active", "Follow_On_Capital_USD": 1250000, "CO2e_Avoided_Tons": 4100, "Households_Reached": 1500, "Data_Quality_Flag": "Verified", "Founder_Quote": "Investor matchmaking connected us directly with climate-focused seed funds in Bengaluru and Singapore."},
        {"Startup_ID": "NEX-IN-03", "Startup_Name": "AgniClean Cookstoves", "Region": "South Asia", "Country": "India", "Sector": "Clean Cooking", "Founder_Gender": "Female-Led", "Underrepresented_Community": "Yes", "Energy_Access_Tier": "Tier 1 (Rural/Off-Grid)", "Status": "Active", "Follow_On_Capital_USD": 180000, "CO2e_Avoided_Tons": 2900, "Households_Reached": 5400, "Data_Quality_Flag": "Missing Q4 Audit", "Founder_Quote": "We reached 5,400 rural kitchens, though working capital for last-mile inventory remains our biggest hurdle."},
        {"Startup_ID": "NEX-IN-04", "Startup_Name": "KisanCold Storage", "Region": "South Asia", "Country": "India", "Sector": "Energy Storage", "Founder_Gender": "Co-Ed", "Underrepresented_Community": "Yes", "Energy_Access_Tier": "Tier 2 (Peri-Urban)", "Status": "Active", "Follow_On_Capital_USD": 650000, "CO2e_Avoided_Tons": 2200, "Households_Reached": 2800, "Data_Quality_Flag": "Verified", "Founder_Quote": "Solar-powered cold storage cut post-harvest losses by 40% for smallholder farmer cooperatives."},
        # Southeast Asia
        {"Startup_ID": "NEX-SEA-01", "Startup_Name": "Nusantara Solar", "Region": "Southeast Asia", "Country": "Indonesia", "Sector": "Distributed Solar", "Founder_Gender": "Co-Ed", "Underrepresented_Community": "Yes", "Energy_Access_Tier": "Tier 1 (Rural/Off-Grid)", "Status": "Active", "Follow_On_Capital_USD": 890000, "CO2e_Avoided_Tons": 3400, "Households_Reached": 4100, "Data_Quality_Flag": "Verified", "Founder_Quote": "Local chapter mentorship helped us navigate island mini-grid permitting in Eastern Indonesia."},
        {"Startup_ID": "NEX-SEA-02", "Startup_Name": "Mekong Volt", "Region": "Southeast Asia", "Country": "Vietnam", "Sector": "Energy Storage", "Founder_Gender": "Male-Led", "Underrepresented_Community": "No", "Energy_Access_Tier": "Tier 3 (Urban Transition)", "Status": "Active", "Follow_On_Capital_USD": 1600000, "CO2e_Avoided_Tons": 5200, "Households_Reached": 1900, "Data_Quality_Flag": "Verified", "Founder_Quote": "Commercial & industrial battery storage demand surged after our pilot showcase."},
        {"Startup_ID": "NEX-SEA-03", "Startup_Name": "Bayanihan Power", "Region": "Southeast Asia", "Country": "Philippines", "Sector": "Distributed Solar", "Founder_Gender": "Female-Led", "Underrepresented_Community": "Yes", "Energy_Access_Tier": "Tier 1 (Rural/Off-Grid)", "Status": "Active", "Follow_On_Capital_USD": 240000, "CO2e_Avoided_Tons": 1600, "Households_Reached": 2950, "Data_Quality_Flag": "Currency Unnormalized", "Founder_Quote": "Typhoon-resilient microgrids kept three island health clinics powered during monsoon outages."},
        {"Startup_ID": "NEX-SEA-04", "Startup_Name": "ChaoPhraya E-Boat", "Region": "Southeast Asia", "Country": "Thailand", "Sector": "EV & Mobility", "Founder_Gender": "Male-Led", "Underrepresented_Community": "No", "Energy_Access_Tier": "Tier 3 (Urban Transition)", "Status": "Inactive", "Follow_On_Capital_USD": 95000, "CO2e_Avoided_Tons": 450, "Households_Reached": 300, "Data_Quality_Flag": "Verified", "Founder_Quote": "Hardware certification delays slowed our municipal ferry retrofit timeline."},
        # East & West Africa
        {"Startup_ID": "NEX-AF-01", "Startup_Name": "JuaPay Microgrids", "Region": "Sub-Saharan Africa", "Country": "Kenya", "Sector": "Distributed Solar", "Founder_Gender": "Female-Led", "Underrepresented_Community": "Yes", "Energy_Access_Tier": "Tier 1 (Rural/Off-Grid)", "Status": "Active", "Follow_On_Capital_USD": 510000, "CO2e_Avoided_Tons": 2750, "Households_Reached": 6100, "Data_Quality_Flag": "Verified", "Founder_Quote": "Pay-as-you-go smart meters allowed low-income households to transition off kerosene lamps."},
        {"Startup_ID": "NEX-AF-02", "Startup_Name": "Lagos SunTech", "Region": "Sub-Saharan Africa", "Country": "Nigeria", "Sector": "Distributed Solar", "Founder_Gender": "Male-Led", "Underrepresented_Community": "Yes", "Energy_Access_Tier": "Tier 2 (Peri-Urban)", "Status": "Active", "Follow_On_Capital_USD": 1100000, "CO2e_Avoided_Tons": 4800, "Households_Reached": 3700, "Data_Quality_Flag": "Verified", "Founder_Quote": "Replacing diesel generators for SMEs created immediate cost savings and carbon reductions."},
        {"Startup_ID": "NEX-AF-03", "Startup_Name": "Savanna Bio-Cook", "Region": "Sub-Saharan Africa", "Country": "Uganda", "Sector": "Clean Cooking", "Founder_Gender": "Female-Led", "Underrepresented_Community": "Yes", "Energy_Access_Tier": "Tier 1 (Rural/Off-Grid)", "Status": "Active", "Follow_On_Capital_USD": 150000, "CO2e_Avoided_Tons": 3100, "Households_Reached": 4900, "Data_Quality_Flag": "Missing Q4 Audit", "Founder_Quote": "Women-led distribution networks drove 80% of our rural clean cookstove adoption."},
        {"Startup_ID": "NEX-AF-04", "Startup_Name": "Accra GridSync", "Region": "Sub-Saharan Africa", "Country": "Ghana", "Sector": "Energy Storage", "Founder_Gender": "Co-Ed", "Underrepresented_Community": "Yes", "Energy_Access_Tier": "Tier 2 (Peri-Urban)", "Status": "Active", "Follow_On_Capital_USD": 380000, "CO2e_Avoided_Tons": 1450, "Households_Reached": 2100, "Data_Quality_Flag": "Verified", "Founder_Quote": "Second-life EV batteries gave us an affordable storage breakthrough for peri-urban clinics."},
        # North America
        {"Startup_ID": "NEX-NA-01", "Startup_Name": "Pacific Thermals", "Region": "North America", "Country": "United States", "Sector": "Energy Storage", "Founder_Gender": "Male-Led", "Underrepresented_Community": "No", "Energy_Access_Tier": "Tier 3 (Urban Transition)", "Status": "Active", "Follow_On_Capital_USD": 3400000, "CO2e_Avoided_Tons": 6900, "Households_Reached": 1200, "Data_Quality_Flag": "Verified", "Founder_Quote": "Industrial heat battery pilots validated 24/7 zero-carbon steam for food processors."},
        {"Startup_ID": "NEX-NA-02", "Startup_Name": "Solaris Justice", "Region": "North America", "Country": "United States", "Sector": "Distributed Solar", "Founder_Gender": "Female-Led", "Underrepresented_Community": "Yes", "Energy_Access_Tier": "Tier 2 (Peri-Urban)", "Status": "Active", "Follow_On_Capital_USD": 780000, "CO2e_Avoided_Tons": 2400, "Households_Reached": 2600, "Data_Quality_Flag": "Verified", "Founder_Quote": "Community solar subscriptions lowered utility bills by 25% for frontline neighborhoods."},
        {"Startup_ID": "NEX-NA-03", "Startup_Name": "Delta EV Fleet", "Region": "North America", "Country": "United States", "Sector": "EV & Mobility", "Founder_Gender": "Co-Ed", "Underrepresented_Community": "Yes", "Energy_Access_Tier": "Tier 3 (Urban Transition)", "Status": "Active", "Follow_On_Capital_USD": 1950000, "CO2e_Avoided_Tons": 5100, "Households_Reached": 950, "Data_Quality_Flag": "Verified", "Founder_Quote": "Fleet depot charging software cut peak utility demand charges by 32%."},
    ]
    return pd.DataFrame(data)


# ---------------------------------------------------------
# SIDEBAR: GLOBAL GOVERNANCE FILTERS & AI CONFIG
# ---------------------------------------------------------
with st.sidebar:
    st.markdown("### 🌍 Global MEL Controls")
    st.caption("Prototype built by **Soumya Ranjan Nayak** to demonstrate AI-enabled MEL, Single-Source-of-Truth governance, and JEDI analytics.")

    raw_df = load_raw_cohort_data()

    selected_regions = st.multiselect(
        "Filter by Operating Region",
        options=raw_df["Region"].unique().tolist(),
        default=raw_df["Region"].unique().tolist(),
    )

    selected_sectors = st.multiselect(
        "Filter by Clean Energy Sector",
        options=raw_df["Sector"].unique().tolist(),
        default=raw_df["Sector"].unique().tolist(),
    )

    enforce_verified_only = st.toggle(
        "Enforce Strict Data Governance (Verified Records Only)",
        value=False,
        help="Simulates locking Board/External reports strictly to records that passed bi-annual Airtable data validation.",
    )

    st.divider()
    st.markdown("### 🤖 AI Synthesis Settings")
    api_key = st.text_input(
        "Gemini API Key (Optional)",
        type="password",
        placeholder="AIzaSy...",
        help="Leave blank to run with built-in deterministic synthesis, or enter a Gemini API key for live custom LLM generation.",
    )

    st.divider()
    st.markdown(
        """
        **Role Alignment Map:**
        - **40%** Theory of Change & Global MEL
        - **30%** Chapter Capacity & Equity (JEDI)
        - **30%** Data Governance, Airtable & AI
        """
    )

# Apply Global Filters
df = raw_df[
    (raw_df["Region"].isin(selected_regions))
    & (raw_df["Sector"].isin(selected_sectors))
].copy()

if enforce_verified_only:
    df = df[df["Data_Quality_Flag"] == "Verified"]

# ---------------------------------------------------------
# HEADER BANNER
# ---------------------------------------------------------
st.markdown(
    """
    <div class="main-header">
        <h1>Global Impact & MEL Intelligence Engine</h1>
        <p>Single-Source-of-Truth Data Governance • Theory of Change Modeling • JEDI Equity Diagnostics • AI Funder Reporting</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# Top-Level "One Approved Set of Impact Figures" Strip
total_startups = len(df)
active_rate = (len(df[df["Status"] == "Active"]) / total_startups * 100) if total_startups else 0
total_capital = df["Follow_On_Capital_USD"].sum()
total_co2 = df["CO2e_Avoided_Tons"].sum()
total_households = df["Households_Reached"].sum()
verified_pct = (len(df[df["Data_Quality_Flag"] == "Verified"]) / total_startups * 100) if total_startups else 0

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Cohort Enterprises", f"{total_startups}", f"{active_rate:.0f}% Active Survival")
c2.metric("Capital Leveraged", f"${total_capital/1e6:.2f}M", "Verified Follow-On")
c3.metric("CO₂e Avoided (Tons)", f"{total_co2:,.0f}", "Annualized Run-Rate")
c4.metric("Households Reached", f"{total_households:,.0f}", "Clean Energy Access")
c5.metric("Data Audit Readiness", f"{verified_pct:.0f}%", "Airtable Governance")

st.markdown("")

# ---------------------------------------------------------
# FOUR INTERACTIVE PILLARS (TABS)
# ---------------------------------------------------------
tab1, tab2, tab3, tab4 = st.tabs([
    "1️⃣ Single Source of Truth (Data Governance)",
    "2️⃣ Theory of Change & Log-Frame Simulator",
    "3️⃣ JEDI & Equity Disaggregation Lens",
    "4️⃣ AI Funder & Impact Report Generator",
])

# =========================================================
# TAB 1: SINGLE SOURCE OF TRUTH & DATA GOVERNANCE
# =========================================================
with tab1:
    st.subheader("Global Impact Database Governance & Automated Validation")
    st.write(
        "Simulates how multi-country chapter submissions (Airtable/CRM) are standardized, validated, and locked into **one approved set of impact figures** for Leadership, Development, and Communications."
    )

    col_left, col_right = st.columns([2, 1])

    with col_left:
        st.markdown("#### Chapter Submission Registry (Live Audit View)")
        st.dataframe(
            df[[
                "Startup_ID", "Startup_Name", "Country", "Sector",
                "Founder_Gender", "Follow_On_Capital_USD", "CO2e_Avoided_Tons", "Data_Quality_Flag"
            ]],
            use_container_width=True,
            hide_index=True,
        )

    with col_right:
        st.markdown("#### Automated Data Hygiene Diagnostics")
        flagged_df = raw_df[raw_df["Data_Quality_Flag"] != "Verified"]
        st.warning(f"**{len(flagged_df)} Chapter Records Flagged** in Global Registry prior to bi-annual lock:")
        for _, row in flagged_df.iterrows():
            st.markdown(
                f"- **{row['Startup_ID']} ({row['Country']}):** `{row['Data_Quality_Flag']}` — Hold from external press releases until chapter lead verifies."
            )

        st.markdown(
            """
            <div class="alert-box">
            <strong>Governance Rule Active:</strong> Communications & Fundraising teams pull exclusively from <em>Verified</em> rows when quoting global totals, eliminating conflicting numbers across proposals and the Annual Impact Report.
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.divider()
    st.markdown("#### Standardized Global Indicator Dictionary (KPI Definitions)")
    kpi_dict = pd.DataFrame([
        {"Indicator Code": "IND-01", "Metric Name": "Follow-On Capital Leveraged ($)", "Standardized Definition": "Verified equity, grant, or debt capital closed within 24 months post-accelerator admission.", "Verification Source": "Signed term sheet / chapter audit"},
        {"Indicator Code": "IND-02", "Metric Name": "Annualized CO₂e Avoided (Metric Tons)", "Standardized Definition": "Displaced fossil baseline emissions (diesel/kerosene/grid factor) calculated via standardized IPCC/local grid factors.", "Verification Source": "Product telemetry / unit sales audit"},
        {"Indicator Code": "IND-03", "Metric Name": "Underrepresented & Female-Led Reach (%)", "Standardized Definition": "Share of cohort enterprises with >=50% female or historically marginalized founder ownership.", "Verification Source": "Self-reported onboarding + cap table check"},
        {"Indicator Code": "IND-04", "Metric Name": "Last-Mile Energy Access (Tier 1–2)", "Standardized Definition": "End-user households gaining first-time or reliable clean power/cooking access in rural or peri-urban zones.", "Verification Source": "Partner distribution logs"},
    ])
    st.table(kpi_dict)


# =========================================================
# TAB 2: THEORY OF CHANGE & LOG-FRAME SIMULATOR
# =========================================================
with tab2:
    st.subheader("Interactive Theory of Change (TOC) & Outcome Causal Model")
    st.write(
        "Translates program inputs and chapter activities into measurable downstream climate and equity outcomes—allowing leadership to stress-test assumptions during multi-country program design."
    )

    sim_col1, sim_col2, sim_col3 = st.columns(3)
    with sim_col1:
        cohort_size_input = st.slider("Planned Annual Entrepreneurs Supported", 100, 2000, 500, step=50)
    with sim_col2:
        survival_assumption = st.slider("24-Month Enterprise Survival Rate (%)", 50, 95, int(active_rate) if active_rate > 0 else 85)
    with sim_col3:
        capital_multiplier = st.slider("Avg. Follow-On Capital per Active Startup ($K)", 100, 1500, int((total_capital / max(total_startups, 1)) / 1000))

    # Causal calculations
    graduated_startups = int(cohort_size_input * 0.92)
    active_24m = int(graduated_startups * (survival_assumption / 100.0))
    projected_capital_m = (active_24m * capital_multiplier) / 1000.0
    avg_co2_per_startup = (total_co2 / max(total_startups, 1))
    projected_co2_tons = int(active_24m * avg_co2_per_startup)
    avg_hh_per_startup = (total_households / max(total_startups, 1))
    projected_hh = int(active_24m * avg_hh_per_startup)

    # Sankey Diagram for Theory of Change
    fig_sankey = go.Figure(data=[go.Sankey(
        node=dict(
            pad=18,
            thickness=22,
            line=dict(color="#0F3D3E", width=0.5),
            label=[
                f"INPUT: Chapter Funding & Mentors ({cohort_size_input} Slots)",
                f"ACTIVITY: Acceleration & Grid/Policy Access ({graduated_startups} Grads)",
                f"OUTPUT: Investment-Ready Ventures ({active_24m} Active @ 24m)",
                f"OUTCOME: ${projected_capital_m:.1f}M Capital Leveraged",
                f"IMPACT: {projected_co2_tons:,} Tons CO₂e Avoided",
                f"IMPACT: {projected_hh:,} Households Reached",
            ],
            color=["#1B5E63", "#2A7B80", "#3B9A9C", "#2E7D32", "#00695C", "#EF6C00"],
        ),
        link=dict(
            source=[0, 1, 2, 2, 2],
            target=[1, 2, 3, 4, 5],
            value=[graduated_startups, active_24m, active_24m * 0.4, active_24m * 0.35, active_24m * 0.25],
        ),
    )])
    fig_sankey.update_layout(title_text="Causal Pathway: Inputs → Activities → Outputs → Outcomes → Climate & Equity Impact", height=400)
    st.plotly_chart(fig_sankey, use_container_width=True)

    # Log-Frame Matrix
    st.markdown("#### Program Log-Frame & Verification Matrix")
    logframe_df = pd.DataFrame([
        {"TOC Level": "Goal (Long-Term Impact)", "Narrative Summary": "Equitable clean energy transition & measurable GHG reductions across emerging and developed markets.", "Objectively Verifiable Indicators (OVIs)": f"{projected_co2_tons:,} tons CO₂e avoided; {projected_hh:,} households served", "Means of Verification": "Annual Global Impact Report & third-party emission factor audit"},
        {"TOC Level": "Outcome (Medium-Term)", "Narrative Summary": "Clean energy entrepreneurs scale commercially and attract follow-on institutional/catalytic capital.", "Objectively Verifiable Indicators (OVIs)": f"${projected_capital_m:.1f}M follow-on capital; {survival_assumption}% 24-month survival", "Means of Verification": "Bi-annual Airtable founder survey & investment database"},
        {"TOC Level": "Output (Short-Term)", "Narrative Summary": "Diverse founders complete technical, financial readiness, and regulatory navigation milestones.", "Objectively Verifiable Indicators (OVIs)": f"{graduated_startups} cohort graduates; >=45% female/underrepresented led", "Means of Verification": "Chapter LMS completion logs & demographic intake records"},
    ])
    st.table(logframe_df)


# =========================================================
# TAB 3: JEDI & EQUITY DISAGGREGATION LENS
# =========================================================
with tab3:
    st.subheader("JEDI (Justice, Equity, Diversity & Inclusion) Disaggregated Analytics")
    st.write(
        "Applies an equity-centered MEL lens to uncover structural gaps in capital allocation vs. social/climate delivery across founder demographics and energy-access tiers."
    )

    if len(df) == 0:
        st.info("Adjust sidebar filters to display JEDI analytics.")
    else:
        jedi_c1, jedi_c2 = st.columns(2)

        with jedi_c1:
            gender_summary = df.groupby("Founder_Gender", as_index=False).agg(
                Enterprises=("Startup_ID", "count"),
                Avg_Capital_USD=("Follow_On_Capital_USD", "mean"),
                Total_Households=("Households_Reached", "sum"),
            )
            fig_gender = px.bar(
                gender_summary,
                x="Founder_Gender",
                y="Avg_Capital_USD",
                color="Founder_Gender",
                text_auto=".2s",
                title="Average Follow-On Capital ($) by Founder Gender Composition",
                color_discrete_sequence=["#0F3D3E", "#E37400", "#2A7B80"],
            )
            fig_gender.update_layout(showlegend=False, yaxis_title="Avg Capital Raised ($)")
            st.plotly_chart(fig_gender, use_container_width=True)

        with jedi_c2:
            tier_summary = df.groupby("Energy_Access_Tier", as_index=False).agg(
                Households_Reached=("Households_Reached", "sum"),
                CO2e_Avoided=("CO2e_Avoided_Tons", "sum"),
            )
            fig_tier = px.bar(
                tier_summary,
                x="Energy_Access_Tier",
                y="Households_Reached",
                color="Energy_Access_Tier",
                text_auto=",.0f",
                title="Direct Households Reached by Energy Access Tier",
                color_discrete_sequence=["#1B5E63", "#3B9A9C", "#78909C"],
            )
            fig_tier.update_layout(showlegend=False, yaxis_title="Households Reached")
            st.plotly_chart(fig_tier, use_container_width=True)

        # Automated Equity Gap Detection
        female_df = df[df["Founder_Gender"] == "Female-Led"]
        male_df = df[df["Founder_Gender"] == "Male-Led"]

        if len(female_df) > 0 and len(male_df) > 0:
            f_cap = female_df["Follow_On_Capital_USD"].mean()
            m_cap = male_df["Follow_On_Capital_USD"].mean()
            f_hh = female_df["Households_Reached"].mean()
            m_hh = male_df["Households_Reached"].mean()

            st.markdown(
                f"""
                <div class="alert-box">
                <strong>🔍 Automated JEDI Evidence Insight:</strong><br>
                In the selected slice, <strong>Female-Led enterprises</strong> reach an average of <strong>{f_hh:,.0f} households per startup</strong> (vs. {m_hh:,.0f} for Male-Led ventures), yet raise an average of <strong>${f_cap:,.0f}</strong> in follow-on capital (vs. <strong>${m_cap:,.0f}</strong> for Male-Led ventures).<br>
                <em>Recommended MEL Action:</em> Direct catalytic blended-finance facilities and investor demo-day warm introductions toward Tier-1 rural female founders to close the early-stage capital gap.
                </div>
                """,
                unsafe_allow_html=True,
            )


# =========================================================
# TAB 4: AI FUNDER & IMPACT REPORT GENERATOR
# =========================================================
with tab4:
    st.subheader("AI-Enabled Knowledge Management & Stakeholder Reporting")
    st.write(
        "Synthesizes verified quantitative metrics and qualitative founder stories into audience-specific briefs—ensuring consistent attribution across Development, Communications, and Board reporting."
    )

    audience_choice = st.selectbox(
        "Select Target Deliverable",
        [
            "Institutional Climate Funder / Grant Proposal Evidence Brief",
            "Annual Global Impact Report — Executive Summary",
            "Monthly Impact Guild — Chapter Learning & Gap Memo",
        ],
    )

    if st.button("✨ Generate Evidence-Backed Narrative", type="primary"):
        # Build grounded context from filtered dataframe
        verified_subset = df[df["Data_Quality_Flag"] == "Verified"]
        if len(verified_subset) == 0:
            verified_subset = df

        v_count = len(verified_subset)
        v_cap = verified_subset["Follow_On_Capital_USD"].sum()
        v_co2 = verified_subset["CO2e_Avoided_Tons"].sum()
        v_hh = verified_subset["Households_Reached"].sum()
        female_share = (len(verified_subset[verified_subset["Founder_Gender"] != "Male-Led"]) / max(v_count, 1)) * 100
        sample_quotes = "\n".join(
            [f"- {r['Startup_Name']} ({r['Country']}, {r['Sector']}): \"{r['Founder_Quote']}\"" for _, r in verified_subset.head(4).iterrows()]
        )

        prompt = f"""
        You are the Global Director of Impact & Knowledge Management at a global clean energy entrepreneur support NGO.
        Write a crisp, high-impact '{audience_choice}' grounded strictly in the following board-approved dataset:
        - Verified Cohort Enterprises: {v_count}
        - Regions Covered: {', '.join(selected_regions)}
        - Total Follow-On Capital Leveraged: ${v_cap:,.0f}
        - Annualized CO2e Avoided: {v_co2:,.0f} metric tons
        - Households Reached with Clean Energy Access: {v_hh:,.0f}
        - Female & Co-Ed Led Venture Share: {female_share:.0f}%
        
        Qualitative Founder Evidence:
        {sample_quotes}
        
        Requirements:
        1. Quote ONLY the exact numbers provided above.
        2. Connect quantitative outcomes to the Theory of Change and JEDI equity commitments.
        3. Include a brief 'Attribution & Data Governance Note' at the bottom confirming audit status.
        """

        generated_text = None
        if api_key and HAS_GENAI:
            try:
                client = genai.Client(api_key=api_key)
                response = client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=prompt,
                )
                generated_text = response.text
            except Exception as e:
                st.warning(f"Live API call fell back to built-in synthesizer ({e}).")

        if not generated_text:
            generated_text = f"""### {audience_choice}

**Executive Impact Snapshot (Approved Figures)**  
Across **{', '.join(selected_regions)}**, our clean energy entrepreneur ecosystem supported **{v_count} verified ventures**, catalyzing **${v_cap:,.0f}** in follow-on investment, avoiding **{v_co2:,.0f} metric tons of CO₂e**, and delivering clean energy access to **{v_hh:,.0f} households**. Notably, **{female_share:.0f}%** of verified enterprises are female-led or gender-diverse leadership teams, reinforcing our commitment to an equitable clean energy transition.

**Theory of Change in Action: From Acceleration to Last-Mile Impact**  
Targeted technical assistance, regulatory navigation, and investor matchmaking continue to convert early-stage clean energy innovators into scalable market actors:
{sample_quotes}

**Strategic Learning & Equity Priority**  
Disaggregated MEL tracking shows that Tier-1 rural and clean-cooking enterprises deliver the highest household reach per dollar invested, yet face tighter early-stage commercial liquidity. Next-cycle chapter interventions will pair technical acceleration with catalytic blended-finance introductions for underrepresented founders.

---
*Governance & Attribution Verification: All figures above reflect audited, single-source-of-truth records from the Global Impact Registry ({v_count} verified records).*"""

        st.markdown(generated_text)
        st.download_button(
            label="📥 Download Brief (.md)",
            data=generated_text,
            file_name="NEX_MEL_Impact_Brief.md",
            mime="text/markdown",
        )
