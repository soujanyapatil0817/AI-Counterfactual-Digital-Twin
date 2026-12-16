import streamlit as st
import networkx as nx
import matplotlib.pyplot as plt
import pandas as pd
import joblib

# ==========================================
# 1. STREAMLIT CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="AI Digital Twin",
    page_icon="⚡",
    layout="wide"
)

# ==========================================
# PROFESSIONAL CONTROL-ROOM DASHBOARD THEME
# ==========================================

st.markdown("""
<style>
:root {
    --bg-main: #081321;
    --bg-panel: #102238;
    --bg-panel-soft: #142b43;
    --border: #294760;
    --cyan: #42d9f5;
    --blue: #1688d4;
    --text-main: #edf6ff;
    --text-muted: #a8bfd2;
}

/* Main background and page spacing */
.stApp {
    background:
        radial-gradient(circle at 85% 0%, rgba(16, 111, 153, 0.22), transparent 32%),
        linear-gradient(145deg, #07111f 0%, #0b1929 52%, #0b2032 100%);
    color: var(--text-main);
}

.block-container {
    max-width: 1500px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

/* Typography */
h1, h2, h3, h4 {
    color: var(--text-main) !important;
    font-weight: 750 !important;
    letter-spacing: -0.02em;
}

h2 {
    padding-bottom: 0.55rem;
    border-bottom: 1px solid rgba(66, 217, 245, 0.20);
}

p, li, label, [data-testid="stMarkdownContainer"] {
    color: #d4e2ef;
}

/* Hero banner */
.hero-card {
    position: relative;
    overflow: hidden;
    padding: 32px 34px;
    margin: 4px 0 26px 0;
    border: 1px solid rgba(66, 217, 245, 0.35);
    border-radius: 22px;
    background:
        radial-gradient(circle at 92% 18%, rgba(66, 217, 245, 0.22), transparent 28%),
        linear-gradient(115deg, #102943 0%, #124363 55%, #07516a 100%);
    box-shadow: 0 16px 42px rgba(0, 0, 0, 0.26);
}

.hero-eyebrow {
    color: #8be9fa;
    font-size: 0.72rem;
    font-weight: 800;
    letter-spacing: 0.22em;
    text-transform: uppercase;
    margin-bottom: 13px;
}

.hero-title {
    color: #ffffff;
    font-size: clamp(1.65rem, 3vw, 2.45rem);
    font-weight: 850;
    line-height: 1.18;
    margin-bottom: 12px;
}

.hero-subtitle {
    color: #d5edf8;
    font-size: 1.02rem;
    line-height: 1.55;
    max-width: 850px;
}

.hero-tags {
    margin-top: 18px;
}

.hero-tag {
    display: inline-block;
    padding: 7px 12px;
    margin: 4px 7px 0 0;
    border: 1px solid rgba(139, 233, 250, 0.36);
    border-radius: 999px;
    background: rgba(7, 25, 43, 0.32);
    color: #d5f8ff;
    font-size: 0.75rem;
    font-weight: 650;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0c1c2d 0%, #091522 100%);
    border-right: 1px solid #203a51;
}

.sidebar-brand {
    padding: 14px 12px 18px 12px;
    margin-bottom: 12px;
    border: 1px solid rgba(66, 217, 245, 0.24);
    border-radius: 16px;
    background: linear-gradient(135deg, #122d46, #0d3d56);
}

.sidebar-brand-title {
    color: #f2fbff;
    font-size: 1.02rem;
    font-weight: 850;
}

.sidebar-brand-subtitle {
    margin-top: 5px;
    color: #a9d9e8;
    font-size: 0.72rem;
    letter-spacing: 0.08em;
    text-transform: uppercase;
}

.sidebar-section {
    color: #7ddff1;
    margin: 17px 0 8px 4px;
    font-size: 0.70rem;
    font-weight: 800;
    letter-spacing: 0.15em;
    text-transform: uppercase;
}

.nav-link {
    display: block;
    padding: 9px 11px;
    margin: 5px 0;
    border: 1px solid rgba(81, 119, 148, 0.28);
    border-radius: 10px;
    background: rgba(20, 43, 67, 0.70);
    color: #dcecf7 !important;
    text-decoration: none !important;
    font-size: 0.83rem;
    transition: all 0.18s ease;
}

.nav-link:hover {
    border-color: #42d9f5;
    background: rgba(20, 94, 125, 0.55);
    color: #ffffff !important;
}

/* Metric cards */
[data-testid="stMetric"] {
    min-height: 112px;
    padding: 17px 18px;
    border: 1px solid #294a65;
    border-radius: 16px;
    background: linear-gradient(145deg, #142d46 0%, #102238 100%);
    box-shadow: 0 8px 20px rgba(0, 0, 0, 0.18);
}

[data-testid="stMetricLabel"] {
    color: #b7cbdc !important;
    font-weight: 650;
}

[data-testid="stMetricValue"] {
    color: #62e2f4 !important;
    font-weight: 800;
}

/* Buttons */
.stButton > button {
    min-height: 44px;
    padding: 0.55rem 1.05rem;
    border: 1px solid rgba(116, 229, 247, 0.28);
    border-radius: 11px;
    background: linear-gradient(100deg, #0879b9 0%, #079fbd 100%);
    color: #ffffff !important;
    font-weight: 750;
    transition: all 0.18s ease;
}

.stButton > button:hover {
    border-color: #8bf0ff;
    background: linear-gradient(100deg, #0b91d8 0%, #08b6d0 100%);
    box-shadow: 0 0 20px rgba(28, 195, 226, 0.22);
    transform: translateY(-1px);
}

/* Inputs and dropdowns */
[data-baseweb="select"] > div,
[data-baseweb="input"] > div {
    background: #10263b;
    border-color: #34536d;
    border-radius: 10px;
}

[data-baseweb="select"] span,
[data-baseweb="input"] input {
    color: #eaf6ff !important;
}

[data-testid="stSlider"] [data-baseweb="slider"] {
    color: #42d9f5;
}

/* Tables, charts, expanders and alerts */
[data-testid="stDataFrame"],
[data-testid="stTable"] {
    border: 1px solid #294760;
    border-radius: 12px;
    overflow: hidden;
}

[data-testid="stAlert"] {
    border-radius: 12px;
    border-width: 1px;
}

[data-testid="stExpander"] {
    border: 1px solid #294760;
    border-radius: 12px;
    background: rgba(16, 34, 56, 0.62);
}

[data-testid="stVegaLiteChart"],
[data-testid="stPlotlyChart"],
[data-testid="stPyplot"] {
    border: 1px solid rgba(55, 93, 121, 0.72);
    border-radius: 14px;
    background: rgba(13, 30, 47, 0.72);
    padding: 8px;
}

/* Dividers and captions */
hr {
    border-color: rgba(91, 140, 171, 0.30) !important;
}

[data-testid="stCaptionContainer"] {
    color: #91aabd;
}

/* Keep links readable */
a {
    color: #65dff4;
}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero-card">
    <div class="hero-eyebrow">AI Power System Intelligence</div>
    <div class="hero-title">⚡ AI-Driven Counterfactual Digital Twin</div>
    <div class="hero-subtitle">
        Predicting Cascading Failures and Optimizing Emergency Response
        through intelligent grid simulation, risk analysis and recovery planning.
    </div>
    <div class="hero-tags">
        <span class="hero-tag">⚡ Smart Grid</span>
        <span class="hero-tag">🤖 AI Failure Prediction</span>
        <span class="hero-tag">🔍 Counterfactual Analysis</span>
        <span class="hero-tag">🛠️ Self-Healing Simulation</span>
        <span class="hero-tag">☀️ Renewable Backup</span>
    </div>
</div>
""", unsafe_allow_html=True)

# ==========================================
# 2. LOAD AI MODEL
# ==========================================

try:
    model = joblib.load("failure_model.pkl")
    model_loaded = True
    st.success("AI Failure Prediction Model Loaded Successfully!")

except Exception as error:
    model = None
    model_loaded = False
    st.warning(f"AI model could not be loaded: {error}")

# ==========================================
# 3. POWER GRID CONFIGURATION
# ==========================================

demand = {
    "Area 1": 30,
    "Area 2": 35,
    "Area 3": 25
}

total_demand = sum(demand.values())

# Illustrative consumer categories and priorities.

CONSUMER_PROFILES = {
    "Area 1": {
        "consumer": "Hospital",
        "priority": 1
    },
    "Area 2": {
        "consumer": "Emergency Services",
        "priority": 2
    },
    "Area 3": {
        "consumer": "Residential & Commercial Consumers",
        "priority": 3
    }
}


# ==========================================
# PROFESSIONAL SIDEBAR NAVIGATION
# ==========================================

st.sidebar.markdown("""
<div class="sidebar-brand">
    <div class="sidebar-brand-title">⚡ GRID INTELLIGENCE</div>
    <div class="sidebar-brand-subtitle">Digital Twin Control Center</div>
</div>
<div class="sidebar-section">Dashboard Navigation</div>

<a class="nav-link" href="#section-overview">📊 Power Grid Overview</a>
<a class="nav-link" href="#section-failure">🚨 Failure Simulation</a>
<a class="nav-link" href="#section-counterfactual">🔍 Counterfactual Analysis</a>
<a class="nav-link" href="#section-restoration">🚑 Priority Restoration</a>
<a class="nav-link" href="#section-healing">🛠️ Self-Healing Grid</a>
<a class="nav-link" href="#section-ai">🤖 AI Failure Prediction</a>
<a class="nav-link" href="#section-xai">🔎 Explainable AI</a>
<a class="nav-link" href="#section-weather">🌦️ Weather Risk</a>
<a class="nav-link" href="#section-renewable">☀️ Renewable Backup</a>

<div class="sidebar-section">System Snapshot</div>
""", unsafe_allow_html=True)

st.sidebar.metric("Total Grid Demand", f"{total_demand} MW")
st.sidebar.metric("Connected Consumer Areas", len(demand))

if model_loaded:
    st.sidebar.success("AI model loaded")
else:
    st.sidebar.warning("AI model unavailable")

st.sidebar.caption(
    "Prototype simulation only · Not connected to a live electrical grid"
)


def create_power_grid():

    grid = nx.Graph()

    grid.add_edge(
        "Power Station",
        "Substation A",
        capacity=100
    )

    grid.add_edge(
        "Power Station",
        "Substation B",
        capacity=100
    )

    grid.add_edge(
        "Substation A",
        "Substation B",
        capacity=40
    )

    grid.add_edge(
        "Substation A",
        "Area 1",
        capacity=40
    )

    grid.add_edge(
        "Substation B",
        "Area 2",
        capacity=40
    )

    grid.add_edge(
        "Substation B",
        "Area 3",
        capacity=40
    )

    return grid


# ==========================================
# 4. NORMAL POWER DISTRIBUTION
# ==========================================

def calculate_power(grid):

    edge_loads = {
        tuple(sorted((u, v))): 0.0
        for u, v in grid.edges()
    }

    supplied = {}

    for area, required in demand.items():

        try:

            path = nx.shortest_path(
                grid,
                source="Power Station",
                target=area
            )

            supplied[area] = float(required)

            for index in range(len(path) - 1):

                edge = tuple(sorted((
                    path[index],
                    path[index + 1]
                )))

                edge_loads[edge] += float(required)

        except (nx.NetworkXNoPath, nx.NodeNotFound):

            supplied[area] = 0.0

    return supplied, edge_loads


# ==========================================
# 4A. PRIORITY-BASED POWER ALLOCATION
# ==========================================

def calculate_priority_power(grid):

    edge_loads = {
        tuple(sorted((u, v))): 0.0
        for u, v in grid.edges()
    }

    supplied = {}

    ordered_areas = sorted(
        demand,
        key=lambda area: CONSUMER_PROFILES[area]["priority"]
    )

    for area in ordered_areas:

        required = float(demand[area])
        remaining = required

        try:

            paths = nx.shortest_simple_paths(
                grid,
                source="Power Station",
                target=area
            )

            for path in paths:

                path_edges = [
                    (path[index], path[index + 1])
                    for index in range(len(path) - 1)
                ]

                residual_capacities = []

                for u, v in path_edges:

                    edge_key = tuple(sorted((u, v)))

                    capacity = float(
                        grid[u][v]["capacity"]
                    )

                    residual = max(
                        0.0,
                        capacity - edge_loads[edge_key]
                    )

                    residual_capacities.append(residual)

                if not residual_capacities:
                    continue

                allocatable = min(
                    remaining,
                    min(residual_capacities)
                )

                if allocatable <= 1e-9:
                    continue

                for u, v in path_edges:

                    edge_key = tuple(sorted((u, v)))

                    edge_loads[edge_key] += allocatable

                remaining -= allocatable

                if remaining <= 1e-9:
                    break

        except (nx.NetworkXNoPath, nx.NodeNotFound):
            pass

        supplied[area] = round(
            required - max(0.0, remaining),
            2
        )

    return supplied, edge_loads


def build_priority_status_table(supplied):

    rows = []

    ordered_areas = sorted(
        demand,
        key=lambda area: CONSUMER_PROFILES[area]["priority"]
    )

    for area in ordered_areas:

        profile = CONSUMER_PROFILES[area]

        required = float(demand[area])

        allocated = float(
            supplied.get(area, 0.0)
        )

        unserved = max(
            0.0,
            required - allocated
        )

        rows.append({

            "Consumer Category": profile["consumer"],

            "Grid Area": area,

            "Priority": profile["priority"],

            "Demand (MW)": round(required, 2),

            "Allocated Supply (MW)": round(allocated, 2),

            "Unserved (MW)": round(unserved, 2),

            "Status": (
                "Fully Supplied"
                if unserved <= 1e-9
                else "Partially Supplied"
                if allocated > 0
                else "No Supply"
            )

        })

    return pd.DataFrame(rows)
# ==========================================
# 5. CASCADING FAILURE SIMULATION
# ==========================================

def predict_cascading_failure(failed_component):

    grid = create_power_grid()

    node1, node2 = failed_component.split(" - ", 1)

    if not grid.has_edge(node1, node2):
        raise ValueError(
            f"Unknown grid component: {failed_component}"
        )

    grid.remove_edge(node1, node2)

    failure_log = [
        f"Initial Failure: {node1} - {node2}"
    ]

    cascade_count = 0

    while True:

        _, edge_loads = calculate_power(grid)

        overloaded = []

        for edge, load in edge_loads.items():

            if not grid.has_edge(*edge):
                continue

            capacity = float(
                grid[edge[0]][edge[1]]["capacity"]
            )

            if load > capacity:

                overloaded.append((
                    edge,
                    load,
                    capacity
                ))

        if not overloaded:
            break

        overloaded.sort(
            key=lambda item: item[1] / item[2],
            reverse=True
        )

        edge, load, capacity = overloaded[0]

        grid.remove_edge(*edge)

        cascade_count += 1

        failure_log.append(
            f"Cascade Failure {cascade_count}: "
            f"{edge[0]} - {edge[1]} | "
            f"Load: {load:.2f} MW | "
            f"Capacity: {capacity:.2f} MW"
        )

        if cascade_count >= 10:

            failure_log.append(
                "Cascade simulation stopped at the safety limit."
            )

            break

    final_supply, final_loads = calculate_power(grid)

    return (
        grid,
        final_supply,
        final_loads,
        failure_log
    )


# ==========================================
# 6. AI FAILURE PREDICTION
# ==========================================

def predict_failure(
    utilization,
    capacity,
    previous_failure
):

    if not model_loaded:
        return None, None

    power_flow = capacity * utilization / 100.0

    input_data = pd.DataFrame([{

        "utilization": utilization,

        "capacity": capacity,

        "power_flow": power_flow,

        "previous_failure": previous_failure

    }])

    prediction = int(
        model.predict(input_data)[0]
    )

    if hasattr(model, "predict_proba"):

        probabilities = model.predict_proba(input_data)[0]

        classes = list(model.classes_)

        probability = (
            float(probabilities[classes.index(1)])
            if 1 in classes
            else 0.0
        )

    else:

        probability = float(prediction == 1)

    return prediction, probability


# ==========================================
# 7. DRAW POWER GRID
# ==========================================

def draw_grid(grid, title):

    fig, ax = plt.subplots(
        figsize=(10, 6),
        facecolor="#0b1929"
    )

    ax.set_facecolor("#0b1929")

    pos = nx.spring_layout(
        grid,
        seed=42
    )

    nx.draw(
        grid,
        pos,
        with_labels=True,
        node_color="#123d5b",
        edgecolors="#57dff2",
        linewidths=2.0,
        node_size=2600,
        font_size=8,
        font_color="#f1f8ff",
        font_weight="bold",
        edge_color="#36b8df",
        width=2.4,
        ax=ax
    )

    edge_labels = nx.get_edge_attributes(
        grid,
        "capacity"
    )

    nx.draw_networkx_edge_labels(
        grid,
        pos,
        edge_labels=edge_labels,
        font_color="#c5f4ff",
        font_size=9,
        bbox={
            "facecolor": "#10263b",
            "edgecolor": "#294760",
            "alpha": 0.92,
            "boxstyle": "round,pad=0.2"
        },
        ax=ax
    )

    ax.set_title(
        title,
        color="#edf6ff",
        fontsize=13,
        fontweight="bold",
        pad=16
    )

    ax.axis("off")
    fig.tight_layout()

    st.pyplot(fig)

    plt.close(fig)


# ==========================================
# 8. SELF-HEALING SMART GRID LOGIC
# ==========================================

def simulate_self_healing(failed_component):

    original_grid = create_power_grid()

    baseline_supply, _ = calculate_priority_power(
        original_grid
    )

    (
        damaged_grid,
        _,
        _,
        failure_log
    ) = predict_cascading_failure(failed_component)

    healed_supply, healed_edge_loads = calculate_priority_power(
        damaged_grid
    )

    original_edges = {
        tuple(sorted((u, v)))
        for u, v in original_grid.edges()
    }

    remaining_edges = {
        tuple(sorted((u, v)))
        for u, v in damaged_grid.edges()
    }

    isolated_edges = sorted(
        original_edges - remaining_edges
    )

    healing_log = [

        f"Fault detected in component: {failed_component}.",

        "Faulty component isolated in the simulation."

    ]

    for edge in isolated_edges:

        healing_log.append(
            f"Isolated line: {edge[0]} - {edge[1]}"
        )

    if len(isolated_edges) > 1:

        healing_log.append(
            "Additional overloaded lines were disconnected "
            "by the cascade simulation."
        )

    healing_log.append(
        "The system checked available network paths and allocated "
        "line capacity according to consumer priority."
    )

    for area in sorted(
        demand,
        key=lambda item: CONSUMER_PROFILES[item]["priority"]
    ):

        required = demand[area]

        allocated = healed_supply.get(area, 0.0)

        consumer = CONSUMER_PROFILES[area]["consumer"]

        if allocated >= required - 1e-9:

            status = "full supply maintained"

        elif allocated > 0:

            status = (
                f"partial supply: {allocated:.2f} "
                f"of {required} MW"
            )

        else:

            status = "no grid route available"

        healing_log.append(
            f"{consumer}: {status}."
        )

    total_after = sum(healed_supply.values())

    unserved = max(
        0.0,
        total_demand - total_after
    )

    if unserved <= 1e-9:

        healing_log.append(
            "Simulation result: all demand is supplied "
            "after network reconfiguration."
        )

    else:

        healing_log.append(
            f"Simulation result: {unserved:.2f} MW remains unserved."
        )

    return (
        damaged_grid,
        baseline_supply,
        healed_supply,
        healed_edge_loads,
        healing_log,
        isolated_edges
    )


# ==========================================
# 9. WEATHER RISK ESTIMATION
# ==========================================

def calculate_weather_risk(
    temperature,
    wind_speed,
    rainfall
):

    score = 0.0

    reasons = []

    if temperature >= 45:

        score += 0.30
        reasons.append("Very high temperature")

    elif temperature >= 40:

        score += 0.20
        reasons.append("High temperature")

    elif temperature >= 35:

        score += 0.10
        reasons.append("Elevated temperature")

    if wind_speed >= 90:

        score += 0.35
        reasons.append("Very strong wind")

    elif wind_speed >= 60:

        score += 0.25
        reasons.append("Strong wind")

    elif wind_speed >= 40:

        score += 0.10
        reasons.append("Moderate-to-strong wind")

    if rainfall >= 75:

        score += 0.35
        reasons.append("Very heavy rainfall")

    elif rainfall >= 40:

        score += 0.25
        reasons.append("Heavy rainfall")

    elif rainfall >= 15:

        score += 0.10
        reasons.append("Moderate rainfall")

    return min(score, 1.0), reasons


# ==========================================
# 10. RENEWABLE ENERGY BACKUP LOGIC
# ==========================================

def apply_renewable_backup(
    grid_supply,
    solar_available,
    battery_available
):

    solar_remaining = float(solar_available)

    battery_remaining = float(battery_available)

    rows = []

    final_supply = {}

    ordered_areas = sorted(
        demand,
        key=lambda area: CONSUMER_PROFILES[area]["priority"]
    )

    for area in ordered_areas:

        required = float(demand[area])

        grid_amount = min(
            required,
            max(0.0, float(grid_supply.get(area, 0.0)))
        )

        deficit = max(
            0.0,
            required - grid_amount
        )

        solar_used = min(
            deficit,
            solar_remaining
        )

        solar_remaining -= solar_used

        deficit_after_solar = deficit - solar_used

        battery_used = min(
            deficit_after_solar,
            battery_remaining
        )

        battery_remaining -= battery_used

        backup_used = solar_used + battery_used

        total_area_supply = min(
            required,
            grid_amount + backup_used
        )

        unserved = max(
            0.0,
            required - total_area_supply
        )

        final_supply[area] = round(
            total_area_supply,
            2
        )

        rows.append({

            "Consumer Category": CONSUMER_PROFILES[area]["consumer"],

            "Grid Area": area,

            "Priority": CONSUMER_PROFILES[area]["priority"],

            "Demand (MW)": round(required, 2),

            "Grid Supply (MW)": round(grid_amount, 2),

            "Solar Used (MW)": round(solar_used, 2),

            "Battery Used (MW)": round(battery_used, 2),

            "Total Supply (MW)": round(total_area_supply, 2),

            "Unserved (MW)": round(unserved, 2)

        })

    result_df = pd.DataFrame(rows)

    solar_used_total = float(
        result_df["Solar Used (MW)"].sum()
    )

    battery_used_total = float(
        result_df["Battery Used (MW)"].sum()
    )

    return (
        final_supply,
        result_df,
        solar_used_total,
        battery_used_total,
        solar_remaining,
        battery_remaining
    )


# ==========================================
# 11. EXPLAINABLE AI (XAI) HELPERS
# ==========================================

def get_model_feature_importance():

    if not model_loaded or not hasattr(
        model,
        "feature_importances_"
    ):
        return None

    names = getattr(
        model,
        "feature_names_in_",
        [
            "utilization",
            "capacity",
            "power_flow",
            "previous_failure"
        ]
    )

    values = model.feature_importances_

    if len(names) != len(values):

        names = [
            f"Feature {index + 1}"
            for index in range(len(values))
        ]

    importance_df = pd.DataFrame({

        "Feature": list(names),

        "Importance": [
            float(value)
            for value in values
        ]

    }).sort_values(
        "Importance",
        ascending=False
    )

    return importance_df
# 12. INITIAL POWER GRID DASHBOARD
# ==========================================

st.markdown(
    '<div id="section-overview"></div>',
    unsafe_allow_html=True
)

st.header("📊 Power Grid Overview")

grid = create_power_grid()

initial_supply, initial_loads = calculate_power(grid)

total_supplied = sum(initial_supply.values())

unserved_initial = total_demand - total_supplied

col1, col2, col3 = st.columns(3)

col1.metric(
    "Total Demand",
    f"{total_demand} MW"
)

col2.metric(
    "Electricity Supplied",
    f"{total_supplied:.2f} MW"
)

col3.metric(
    "Unserved Electricity",
    f"{unserved_initial:.2f} MW"
)

st.subheader("🔌 Initial Power Grid Network")

draw_grid(
    grid,
    "Initial Power Grid Network"
)

st.subheader("🏙️ Initial Area-wise Electricity Supply")

for area, value in initial_supply.items():

    st.write(
        f"{area}: {value:.2f} MW / {demand[area]} MW"
    )

st.divider()


# ==========================================
# 13. FAILURE COMPONENT SELECTION
# ==========================================

st.markdown(
    '<div id="section-failure"></div>',
    unsafe_allow_html=True
)

st.header("🚨 Power Grid Failure Simulation")

components = [

    "Power Station - Substation A",

    "Power Station - Substation B",

    "Substation A - Substation B",

    "Substation A - Area 1",

    "Substation B - Area 2",

    "Substation B - Area 3"

]

selected_component = st.selectbox(
    "Select transmission component to simulate failure",
    components
)


# ==========================================
# 14. CASCADING FAILURE ANALYSIS
# ==========================================

if st.button("🚨 Predict Cascading Failure"):

    (
        failed_grid,
        failed_supply,
        failed_loads,
        failure_log
    ) = predict_cascading_failure(selected_component)

    total_failed_supply = sum(
        failed_supply.values()
    )

    unserved = total_demand - total_failed_supply

    st.divider()

    st.header("📊 Cascading Failure Results")

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Total Demand",
        f"{total_demand} MW"
    )

    c2.metric(
        "Electricity Supplied",
        f"{total_failed_supply:.2f} MW"
    )

    c3.metric(
        "Unserved Electricity",
        f"{unserved:.2f} MW"
    )

    st.subheader("⚠️ Failure Propagation Log")

    for event in failure_log:
        st.error(event)

    st.subheader("🏙️ Area-wise Electricity Supply")

    for area, value in failed_supply.items():

        st.write(
            f"{area}: {value:.2f} MW / {demand[area]} MW"
        )

    if len(failure_log) > 1:

        st.warning(
            "Cascading failure detected! "
            "Multiple transmission components failed."
        )

    elif unserved > 0:

        st.warning(
            "Initial component failure detected. "
            "Some electricity demand is unserved."
        )

    else:

        st.success(
            "Grid successfully handled the component failure!"
        )

    st.subheader("🔌 Updated Power Grid Network")

    draw_grid(
        failed_grid,
        "Power Grid After Failure"
    )

    st.subheader("🚦 Final Grid Status")

    if unserved <= 1e-9:

        st.success(
            "All electricity demand is supplied!"
        )

    else:

        st.error(
            f"{unserved:.2f} MW electricity demand is unserved."
        )

st.divider()


# ==========================================
# 15. COUNTERFACTUAL SCENARIO ANALYSIS
# ==========================================

st.markdown(
    '<div id="section-counterfactual"></div>',
    unsafe_allow_html=True
)

st.header("🔍 Counterfactual Scenario Analysis")

st.write(
    "Compare normal power grid conditions with "
    "a simulated transmission component failure."
)

if st.button("🔍 Run Counterfactual Analysis"):

    normal_grid = create_power_grid()

    normal_supply, _ = calculate_power(
        normal_grid
    )

    normal_total = sum(normal_supply.values())

    (
        scenario_grid,
        scenario_supply,
        _,
        scenario_log
    ) = predict_cascading_failure(selected_component)

    scenario_total = sum(scenario_supply.values())

    supply_difference = normal_total - scenario_total

    normal_unserved = total_demand - normal_total

    failure_unserved = total_demand - scenario_total

    st.subheader("📊 Scenario Comparison")

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Normal Supply",
        f"{normal_total:.2f} MW"
    )

    c2.metric(
        "After Failure",
        f"{scenario_total:.2f} MW"
    )

    c3.metric(
        "Supply Reduction",
        f"{supply_difference:.2f} MW"
    )

    comparison_data = []

    for area in demand:

        normal_value = normal_supply[area]

        failure_value = scenario_supply[area]

        comparison_data.append({

            "Area": area,

            "Normal Supply (MW)": normal_value,

            "Failure Supply (MW)": failure_value,

            "Electricity Loss (MW)": (
                normal_value - failure_value
            )

        })

    comparison_df = pd.DataFrame(comparison_data)

    st.subheader("🏙️ Area-wise Scenario Comparison")

    st.dataframe(
        comparison_df,
        use_container_width=True,
        hide_index=True
    )

    st.subheader("📈 Electricity Supply Comparison")

    chart_data = pd.DataFrame({

        "Normal Scenario": normal_supply,

        "Failure Scenario": scenario_supply

    })

    st.bar_chart(chart_data)

    st.subheader("⚠️ Failure Impact Analysis")

    st.write(
        "Selected Failed Component:",
        selected_component
    )

    st.write(
        "Total Failure Events:",
        len(scenario_log)
    )

    st.write(
        f"Normal Unserved Electricity: "
        f"{normal_unserved:.2f} MW"
    )

    st.write(
        f"Failure Scenario Unserved Electricity: "
        f"{failure_unserved:.2f} MW"
    )

    st.subheader("💡 Counterfactual Analysis Result")

    if supply_difference > 0:

        st.warning(
            f"The selected failure scenario causes "
            f"{supply_difference:.2f} MW electricity loss."
        )

    else:

        st.success(
            "The power grid maintains electricity supply "
            "despite the selected component failure."
        )

st.divider()


# ==========================================
# 16. PRIORITY-BASED AI EMERGENCY RESTORATION
# ==========================================

st.markdown(
    '<div id="section-restoration"></div>',
    unsafe_allow_html=True
)

st.header("🚑 AI-Based Emergency Restoration")

st.write(
    "The system evaluates possible transmission line repairs "
    "and recommends a restoration strategy based on consumer priority."
)

st.info(
    "Simulation mapping: Area 1 = Hospital (Priority 1), "
    "Area 2 = Emergency Services (Priority 2), "
    "Area 3 = Residential and Commercial Consumers (Priority 3)."
)

if st.button("🚑 Find Best Restoration Strategy"):

    failed_grid, _, _, _ = predict_cascading_failure(
        selected_component
    )

    current_priority_supply, _ = calculate_priority_power(
        failed_grid
    )

    current_supply = sum(
        current_priority_supply.values()
    )

    current_unserved = total_demand - current_supply

    original_grid = create_power_grid()

    failed_edges = [

        (u, v, data["capacity"])

        for u, v, data in original_grid.edges(data=True)

        if not failed_grid.has_edge(u, v)

    ]

    restoration_options = []

    restoration_supply_details = {}

    for u, v, capacity in failed_edges:

        test_grid = failed_grid.copy()

        test_grid.add_edge(
            u,
            v,
            capacity=capacity
        )

        test_priority_supply, _ = calculate_priority_power(
            test_grid
        )

        restored_total = sum(
            test_priority_supply.values()
        )

        _, test_loads = calculate_power(test_grid)

        overloaded_lines = []

        for edge, load in test_loads.items():

            if not test_grid.has_edge(*edge):
                continue

            line_capacity = float(
                test_grid[edge[0]][edge[1]]["capacity"]
            )

            if load > line_capacity:

                overloaded_lines.append(
                    f"{edge[0]} - {edge[1]}"
                )

        improvement = restored_total - current_supply

        repair_action = f"{u} - {v}"

        restoration_supply_details[
            repair_action
        ] = test_priority_supply.copy()

        restoration_options.append({

            "Repair Action": repair_action,

            "Electricity Supplied (MW)": round(
                restored_total, 2
            ),

            "Supply Improvement (MW)": round(
                improvement, 2
            ),

            "Hospital Supply (MW)": round(
                test_priority_supply.get("Area 1", 0), 2
            ),

            "Emergency Services Supply (MW)": round(
                test_priority_supply.get("Area 2", 0), 2
            ),

            "General Consumer Supply (MW)": round(
                test_priority_supply.get("Area 3", 0), 2
            ),

            "Overloaded Lines": len(overloaded_lines),

            "Overload Details": (
                ", ".join(overloaded_lines)
                if overloaded_lines
                else "None"
            )

        })

    st.subheader("📊 Current Grid Condition")

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Current Priority-Based Supply",
        f"{current_supply:.2f} MW"
    )

    c2.metric(
        "Unserved Electricity",
        f"{current_unserved:.2f} MW"
    )

    c3.metric(
        "Failed Components",
        len(failed_edges)
    )

    st.subheader("🏥 Current Priority-Based Electricity Allocation")

    st.dataframe(
        build_priority_status_table(current_priority_supply),
        use_container_width=True,
        hide_index=True
    )

    if restoration_options:

        restoration_options.sort(
            key=lambda option: (

                -option["Hospital Supply (MW)"],

                -option["Emergency Services Supply (MW)"],

                -option["General Consumer Supply (MW)"],

                option["Overloaded Lines"],

                -option["Electricity Supplied (MW)"],

                -option["Supply Improvement (MW)"]

            )
        )

        restoration_df = pd.DataFrame(
            restoration_options
        )

        st.subheader("🔍 Restoration Strategy Evaluation")

        st.dataframe(
                        restoration_df,
            use_container_width=True,
            hide_index=True
        )

        best_action = restoration_options[0]

        best_supply = restoration_supply_details[
            best_action["Repair Action"]
        ]

        st.subheader("🏆 Recommended Restoration Action")

        st.success(
            f"Recommended Repair: "
            f"{best_action['Repair Action']}"
        )

        st.write(
            f"Expected Electricity Supply: "
            f"{best_action['Electricity Supplied (MW)']:.2f} MW"
        )

        st.write(
            f"Expected Improvement: "
            f"{best_action['Supply Improvement (MW)']:.2f} MW"
        )

        st.write(
            f"Remaining Overloaded Lines: "
            f"{best_action['Overloaded Lines']}"
        )

        st.subheader("🚨 Consumer Supply After Recommended Repair")

        st.dataframe(
            build_priority_status_table(best_supply),
            use_container_width=True,
            hide_index=True
        )

        if best_action["Overloaded Lines"] == 0:

            st.info(
                "The recommended repair produces no capacity "
                "violations in the original full-demand check."
            )

        else:

            st.warning(
                "The recommended repair still has transmission "
                "line capacity violations."
            )

        st.subheader("📈 Restoration Strategy Comparison")

        chart_df = restoration_df.set_index(
            "Repair Action"
        )

        st.bar_chart(
            chart_df["Electricity Supplied (MW)"]
        )

        if (
            best_action["Electricity Supplied (MW)"] >= total_demand
            and best_action["Overloaded Lines"] == 0
        ):

            st.success(
                "Full electricity demand can be restored "
                "with the recommended repair!"
            )

        else:

            st.warning(
                "Additional restoration actions are required. "
                "Critical consumers receive electricity first "
                "in this simulation."
            )

    else:

        st.warning(
            "No failed transmission lines were found "
            "for restoration analysis."
        )

    st.caption(
        "Priority allocation uses a simplified simulated power grid "
        "and illustrative consumer categories. It is not a "
        "real-world grid switching system."
    )

st.divider()


# ==========================================
# 17. SELF-HEALING SMART GRID
# ==========================================

st.markdown(
    '<div id="section-healing"></div>',
    unsafe_allow_html=True
)

st.header("🛠️ Self-Healing Smart Grid")

st.write(
    "Simulate automatic fault isolation and network reconfiguration. "
    "The system checks available routes and reallocates line capacity "
    "according to consumer priority."
)

st.info(
    "This is a software simulation of self-healing behaviour. "
    "It does not physically repair or switch real power-grid equipment."
)

if st.button("⚡ Activate Self-Healing Simulation"):

    (
        healing_grid,
        baseline_supply,
        healed_supply,
        healing_loads,
        healing_log,
        isolated_edges
    ) = simulate_self_healing(selected_component)

    baseline_total = sum(baseline_supply.values())

    healed_total = sum(healed_supply.values())

    unserved = max(
        0.0,
        total_demand - healed_total
    )

    retained_percentage = (
        healed_total / baseline_total * 100
        if baseline_total > 0
        else 0.0
    )

    st.subheader("📊 Self-Healing Results")

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Normal Priority Supply",
        f"{baseline_total:.2f} MW"
    )

    c2.metric(
        "Supply After Reconfiguration",
        f"{healed_total:.2f} MW"
    )

    c3.metric(
        "Unserved Electricity",
        f"{unserved:.2f} MW"
    )

    st.metric(
        "Supply Retained",
        f"{retained_percentage:.1f}%"
    )

    st.metric(
        "Lines Isolated",
        len(isolated_edges)
    )

    st.subheader("🏥 Priority-Based Electricity Allocation")

    st.dataframe(
        build_priority_status_table(healed_supply),
        use_container_width=True,
        hide_index=True
    )

    st.subheader("⚙️ Self-Healing Activity Log")

    for event in healing_log:
        st.write("✅", event)

    st.subheader("🔌 Reconfigured Power Grid")

    draw_grid(
        healing_grid,
        "Grid After Simulated Self-Healing Reconfiguration"
    )

    if unserved <= 1e-9:

        st.success(
            "Self-healing simulation maintained all electricity demand."
        )

    else:

        st.warning(
            f"Partial recovery simulated. {unserved:.2f} MW remains unserved; "
            "additional backup supply or infrastructure would be required."
        )

st.divider()


# ==========================================
# 18. AI-BASED TRANSMISSION LINE FAILURE PREDICTION
# ==========================================

st.markdown(
    '<div id="section-ai"></div>',
    unsafe_allow_html=True
)

st.header("🤖 AI-Based Transmission Line Failure Prediction")

st.write(
    "The existing Random Forest model predicts transmission line failure "
    "risk using load utilization, capacity, power flow and previous "
    "failure history."
)

if model_loaded:

    st.subheader("⚙️ Transmission Line Parameters")

    col1, col2 = st.columns(2)

    with col1:

        utilization = st.slider(
            "Load Utilization (%)",
            min_value=20,
            max_value=100,
            value=75,
            key="ai_utilization"
        )

        capacity = st.selectbox(
            "Transmission Line Capacity (MW)",
            [50, 60, 70, 100],
            index=3,
            key="ai_capacity"
        )

    with col2:

        previous_failure = st.selectbox(
            "Previous Failure History",
            [0, 1],
            format_func=lambda value: (
                "Yes" if value == 1 else "No"
            ),
            key="ai_previous_failure"
        )

        power_flow = capacity * utilization / 100.0

        st.metric(
            "Calculated Power Flow",
            f"{power_flow:.2f} MW"
        )

    # ======================================
    # INDIVIDUAL AI PREDICTION
    # ======================================

    if st.button("🤖 Predict Transmission Line Failure"):

        prediction, probability = predict_failure(
            utilization,
            capacity,
            previous_failure
        )

        failure_probability = probability * 100.0

        st.divider()

        st.subheader("📊 AI Prediction Results")

        col1, col2 = st.columns(2)

        col1.metric(
            "Failure Probability",
            f"{failure_probability:.2f}%"
        )

        col2.metric(
            "Load Utilization",
            f"{utilization}%"
        )

        if prediction == 1:

            st.error(
                "⚠️ HIGH FAILURE RISK DETECTED!"
            )

            st.warning(
                "The AI model predicts a high failure risk "
                "under the supplied inputs."
            )

            st.write(
                "Recommended Action: Inspect the simulated "
                "transmission line and consider preventive maintenance."
            )

        else:

            st.success(
                "✅ TRANSMISSION LINE IS STABLE"
            )

            st.info(
                "The AI model predicts a low failure risk "
                "under the supplied inputs."
            )

        st.subheader("📈 Failure Risk Probability")

        st.progress(
            min(1.0, max(0.0, probability))
        )

        st.write(
            f"Predicted Failure Risk: "
            f"{failure_probability:.2f}%"
        )

    # ==========================================
    # 19. EXPLAINABLE AI (XAI)
    # ==========================================

    st.divider()

    st.markdown(
        '<div id="section-xai"></div>',
        unsafe_allow_html=True
    )

    st.header("🔎 Explainable AI (XAI)")

    st.write(
        "This section helps explain which input features have the greatest "
        "overall influence in the trained Random Forest model."
    )

    importance_df = get_model_feature_importance()

    if importance_df is not None:

        st.subheader("📊 Random Forest Feature Importance")

        st.dataframe(
            importance_df,
            use_container_width=True,
            hide_index=True
        )

        importance_chart = importance_df.set_index("Feature")

        st.bar_chart(
            importance_chart["Importance"]
        )

        top_feature = importance_df.iloc[0]

        st.info(
            f"In the trained model, '{top_feature['Feature']}' has the "
            f"highest overall feature importance "
            f"({top_feature['Importance']:.3f})."
        )

    else:

        st.info(
            "This saved model does not expose feature_importances_. "
            "A feature-importance chart cannot be created for this model."
        )

    st.subheader("🧾 Current Prediction Inputs")

    st.write({

        "Load Utilization (%)": utilization,

        "Capacity (MW)": capacity,

        "Power Flow (MW)": round(power_flow, 2),

        "Previous Failure": (
            "Yes" if previous_failure == 1 else "No"
        )

    })

    st.caption(
        "This is a global Random Forest feature-importance explanation, "
        "not a SHAP-based explanation for one individual prediction. "
        "Feature importance shows model reliance, not causation."
    )

    # ==========================================
    # 20. WEATHER-BASED FAILURE RISK
    # ==========================================

    st.divider()

    st.markdown(
        '<div id="section-weather"></div>',
        unsafe_allow_html=True
    )

    st.header("🌦️ Weather-Based Failure Risk Analysis")

    st.write(
        "Weather conditions are used as an additional simulated risk indicator. "
        "The existing Random Forest was not trained with weather columns, so "
        "weather is combined through a transparent rule-based score."
    )

    weather_col1, weather_col2, weather_col3 = st.columns(3)

    with weather_col1:

        temperature = st.slider(
            "Temperature (°C)",
            min_value=-10,
            max_value=55,
            value=30,
            key="weather_temperature"
        )

    with weather_col2:

        wind_speed = st.slider(
            "Wind Speed (km/h)",
            min_value=0,
            max_value=150,
            value=15,
            key="weather_wind"
        )

    with weather_col3:

        rainfall = st.slider(
            "Rainfall (mm/hour)",
            min_value=0,
            max_value=150,
            value=0,
            key="weather_rainfall"
        )

    weather_score, weather_reasons = calculate_weather_risk(
        temperature,
        wind_speed,
        rainfall
    )

    weather_percent = weather_score * 100.0

    current_ml_prediction, current_ml_probability = predict_failure(
        utilization,
        capacity,
        previous_failure
    )

    combined_risk = (
        0.70 * current_ml_probability
        + 0.30 * weather_score
    )

    wcol1, wcol2, wcol3 = st.columns(3)

    wcol1.metric(
        "ML Failure Probability",
        f"{current_ml_probability * 100:.1f}%"
    )

    wcol2.metric(
        "Weather Risk Indicator",
        f"{weather_percent:.1f}%"
    )

    wcol3.metric(
        "Combined Simulation Risk",
        f"{combined_risk * 100:.1f}%"
    )

    st.progress(
        min(1.0, max(0.0, combined_risk))
    )

    if weather_reasons:

        st.warning(
            "Weather risk factors: "
            + ", ".join(weather_reasons)
        )

    else:

        st.success(
            "No elevated weather risk factors were triggered "
            "by the current simulation thresholds."
        )

    st.caption(
        "The weather score and 70/30 combination are illustrative rules "
        "for demonstration. They are not a meteorological forecast or "
        "a weather-trained ML prediction."
    )

    # ==========================================
    # 21. AI-GUIDED CASCADING FAILURE
    # ==========================================

    st.divider()

    st.subheader("⚡ AI-Guided Cascading Failure Simulation")

    st.write(
        "If the Random Forest predicts high failure risk, "
        "this simulation runs the selected component failure scenario."
    )

    if st.button("⚡ Run AI-Guided Simulation"):

        ai_prediction, ai_probability = predict_failure(
            utilization,
            capacity,
            previous_failure
        )

        st.metric(
            "Predicted Failure Probability",
            f"{ai_probability * 100:.2f}%"
        )

        if ai_prediction == 1:

            st.error(
                "⚠️ AI PREDICTED HIGH FAILURE RISK!"
            )

            (
                ai_grid,
                ai_supply,
                ai_loads,
                ai_log
            ) = predict_cascading_failure(
                selected_component
            )

            total_ai_supply = sum(
                ai_supply.values()
            )

            ai_unserved = total_demand - total_ai_supply

            c1, c2, c3 = st.columns(3)

            c1.metric(
                "Total Demand",
                f"{total_demand} MW"
            )

            c2.metric(
                "Electricity Supplied",
                f"{total_ai_supply:.2f} MW"
            )

            c3.metric(
                "Unserved Electricity",
                f"{ai_unserved:.2f} MW"
            )

            st.subheader("⚠️ Failure Propagation Log")

            for event in ai_log:
                st.error(event)

            st.subheader("🏙️ Area-wise Electricity Supply")

            for area, value in ai_supply.items():

                st.write(
                    f"{area}: {value:.2f} MW / {demand[area]} MW"
                )

            st.subheader("🔌 AI-Guided Updated Grid")

            draw_grid(
                ai_grid,
                "AI-Guided Power Grid After Failure"
            )

            if ai_unserved > 0:

                st.warning(
                    f"{ai_unserved:.2f} MW electricity demand is unserved."
                )

            else:

                st.success(
                    "All electricity demand is supplied."
                )

        else:

            st.success(
                "AI predicts low failure risk. "
                "No cascading failure simulation was triggered."
            )

    st.caption(
        "The AI-guided simulation uses your existing trained model "
        "and a simplified power-grid model. It is not a real-world "
        "grid safety or switching system."
    )

else:

    st.warning(
        "AI prediction, XAI, and ML-plus-weather analysis are unavailable "
        "because failure_model.pkl could not be loaded."
    )

    st.info(
        "Check that failure_model.pkl is in the same project folder "
        "as app.py. Do not overwrite it with a model trained using "
        "different input columns."
    )
    # ==========================================
# 22. RENEWABLE ENERGY BACKUP SIMULATION
# ==========================================

st.divider()

st.markdown(
    '<div id="section-renewable"></div>',
    unsafe_allow_html=True
)

st.header("☀️ Renewable Energy Backup Simulation")

st.write(
    "Simulate solar generation and battery backup to support "
    "priority consumers when the main grid has a failure."
)

st.info(
    "The inputs represent available backup power in MW for one "
    "simulation interval. Solar is allocated first, followed by "
    "battery power, according to consumer priority."
)

renew_col1, renew_col2 = st.columns(2)

with renew_col1:

    solar_available = st.slider(
        "Available Solar Backup (MW)",
        min_value=0,
        max_value=100,
        value=20,
        key="solar_backup"
    )

with renew_col2:

    battery_available = st.slider(
        "Available Battery Backup (MW)",
        min_value=0,
        max_value=100,
        value=20,
        key="battery_backup"
    )


if st.button("🔋 Simulate Renewable Backup During Failure"):

    renewable_grid, _, _, renewable_log = (
        predict_cascading_failure(selected_component)
    )

    grid_only_supply, _ = calculate_priority_power(
        renewable_grid
    )

    (
        final_renewable_supply,
        renewable_df,
        solar_used_total,
        battery_used_total,
        solar_left,
        battery_left
    ) = apply_renewable_backup(
        grid_only_supply,
        solar_available,
        battery_available
    )

    grid_total = sum(grid_only_supply.values())

    final_total = sum(final_renewable_supply.values())

    final_unserved = max(
        0.0,
        total_demand - final_total
    )

    st.subheader("📊 Renewable Backup Results")

    rcol1, rcol2, rcol3 = st.columns(3)

    rcol1.metric(
        "Grid-Only Supply",
        f"{grid_total:.2f} MW"
    )

    rcol2.metric(
        "Supply With Backup",
        f"{final_total:.2f} MW"
    )

    rcol3.metric(
        "Remaining Unserved",
        f"{final_unserved:.2f} MW"
    )

    rcol4, rcol5 = st.columns(2)

    rcol4.metric(
        "Solar Used",
        f"{solar_used_total:.2f} MW"
    )

    rcol5.metric(
        "Battery Used",
        f"{battery_used_total:.2f} MW"
    )

    st.subheader("🔌 Priority-Based Backup Allocation")

    st.dataframe(
        renewable_df,
        use_container_width=True,
        hide_index=True
    )

    st.subheader("📉 Grid Supply vs Renewable-Supported Supply")

    chart_data = pd.DataFrame({

        "Grid Only": grid_only_supply,

        "With Renewable Backup": final_renewable_supply

    })

    st.bar_chart(chart_data)

    st.subheader("⚠️ Failure and Backup Log")

    for event in renewable_log:
        st.write("•", event)

    st.write(
        f"Solar backup remaining: {solar_left:.2f} MW"
    )

    st.write(
        f"Battery backup remaining: {battery_left:.2f} MW"
    )

    if final_unserved <= 1e-9:

        st.success(
            "Renewable backup simulation supplies all consumer demand."
        )

    else:

        st.warning(
            f"Renewable backup improves supply, but "
            f"{final_unserved:.2f} MW remains unserved."
        )

    st.caption(
        "This is a simplified one-interval backup simulation. "
        "It does not model solar forecasts, battery charging/discharging "
        "limits, voltage, frequency, or real grid protection constraints."
    )


# ==========================================
# 23. PROJECT FOOTER
# ==========================================

st.divider()

st.caption(
    "⚡ AI-Driven Counterfactual Digital Twin | "
    "Power Grid Simulation Project"
)