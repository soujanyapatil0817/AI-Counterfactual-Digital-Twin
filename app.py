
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

st.title("⚡ AI-Driven Counterfactual Digital Twin")
st.subheader(
    "Predicting Cascading Failures and Optimizing Emergency Response"
)

# ==========================================
# 2. LOAD AI MODEL
# ==========================================

try:
    model = joblib.load("failure_model.pkl")
    model_loaded = True
    st.success("AI Failure Prediction Model Loaded Successfully!")

except (FileNotFoundError, OSError, EOFError):
    model = None
    model_loaded = False
    st.warning(
        "AI model not found. Run failure_prediction.py "
        "to train the model."
    )

# ==========================================
# 3. POWER GRID CONFIGURATION
# ==========================================

demand = {
    "Area 1": 30,
    "Area 2": 35,
    "Area 3": 25
}

total_demand = sum(demand.values())


def create_power_grid():

    grid = nx.Graph()

    grid.add_edge(
        "Power Station", "Substation A",
        capacity=100
    )

    grid.add_edge(
        "Power Station", "Substation B",
        capacity=100
    )

    grid.add_edge(
        "Substation A", "Substation B",
        capacity=40
    )

    grid.add_edge(
        "Substation A", "Area 1",
        capacity=40
    )

    grid.add_edge(
        "Substation B", "Area 2",
        capacity=40
    )

    grid.add_edge(
        "Substation B", "Area 3",
        capacity=40
    )

    return grid


# ==========================================
# 4. POWER DISTRIBUTION
# ==========================================

def calculate_power(grid):

    edge_loads = {
        tuple(sorted((u, v))): 0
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

            supplied[area] = required

            for i in range(len(path) - 1):

                edge = tuple(sorted((
                    path[i],
                    path[i + 1]
                )))

                edge_loads[edge] += required

        except nx.NetworkXNoPath:

            supplied[area] = 0

    return supplied, edge_loads


# ==========================================
# 5. CASCADING FAILURE SIMULATION
# ==========================================

def predict_cascading_failure(failed_component):

    grid = create_power_grid()

    node1, node2 = failed_component.split(" - ")

    grid.remove_edge(node1, node2)

    failure_log = [
        f"Initial Failure: {node1} - {node2}"
    ]

    cascade_count = 0

    while True:

        supplied, edge_loads = calculate_power(grid)

        overloaded = []

        for edge, load in edge_loads.items():

            if not grid.has_edge(*edge):
                continue

            capacity = grid[edge[0]][edge[1]]["capacity"]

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
            f"Load: {load} MW | "
            f"Capacity: {capacity} MW"
        )

        if cascade_count >= 10:
            break

    final_supply, final_loads = calculate_power(grid)

    return grid, final_supply, final_loads, failure_log


# ==========================================
# 6. AI FAILURE PREDICTION
# ==========================================

def predict_failure(utilization, capacity, previous_failure):

    if not model_loaded:
        return None, None

    power_flow = capacity * utilization / 100

    input_data = pd.DataFrame([{
        "utilization": utilization,
        "capacity": capacity,
        "power_flow": power_flow,
        "previous_failure": previous_failure
    }])

    prediction = model.predict(input_data)[0]

    if hasattr(model, "predict_proba"):

        probabilities = model.predict_proba(input_data)[0]

        classes = list(model.classes_)

        if 1 in classes:
            probability = probabilities[classes.index(1)]
        else:
            probability = 0.0

    else:
        probability = float(prediction == 1)

    return int(prediction), float(probability)


# ==========================================
# 7. DRAW POWER GRID
# ==========================================

def draw_grid(grid, title):

    fig, ax = plt.subplots(figsize=(10, 6))

    pos = nx.spring_layout(
        grid,
        seed=42
    )

    nx.draw(
        grid,
        pos,
        with_labels=True,
        node_color="lightblue",
        node_size=2500,
        font_size=8,
        font_weight="bold",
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
        ax=ax
    )

    ax.set_title(title)

    st.pyplot(fig)

    plt.close(fig)


# ==========================================
# 8. INITIAL POWER GRID DASHBOARD
# ==========================================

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
    f"{total_supplied} MW"
)

col3.metric(
    "Unserved Electricity",
    f"{unserved_initial} MW"
)

st.subheader("🔌 Initial Power Grid Network")

draw_grid(grid, "Initial Power Grid Network")

st.subheader("🏙️ Initial Area-wise Electricity Supply")

for area, value in initial_supply.items():

    st.write(
        f"{area}: {value} MW / {demand[area]} MW"
    )

st.divider()


# ==========================================
# 9. FAILURE COMPONENT SELECTION
# ==========================================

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
# 10. CASCADING FAILURE ANALYSIS
# ==========================================

if st.button("🚨 Predict Cascading Failure"):

    (
        failed_grid,
        failed_supply,
        failed_loads,
        failure_log
    ) = predict_cascading_failure(selected_component)

    total_failed_supply = sum(failed_supply.values())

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
        f"{total_failed_supply} MW"
    )

    c3.metric(
        "Unserved Electricity",
        f"{unserved} MW"
    )

    st.subheader("⚠️ Failure Propagation Log")

    for event in failure_log:
        st.error(event)

    st.subheader("🏙️ Area-wise Electricity Supply")

    for area, value in failed_supply.items():

        st.write(
            f"{area}: {value} MW / {demand[area]} MW"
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

    if unserved == 0:

        st.success("All electricity demand is supplied!")

    else:

        st.error(
            f"{unserved} MW electricity demand is unserved."
        )


st.divider()


# ==========================================
# 11. COUNTERFACTUAL SCENARIO ANALYSIS
# ==========================================

st.header("🔍 Counterfactual Scenario Analysis")

st.write(
    "Compare normal power grid conditions with "
    "a simulated transmission component failure."
)

if st.button("🔍 Run Counterfactual Analysis"):

    normal_grid = create_power_grid()

    normal_supply, normal_loads = calculate_power(
        normal_grid
    )

    normal_total = sum(normal_supply.values())

    (
        scenario_grid,
        scenario_supply,
        scenario_loads,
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
        f"{normal_total} MW"
    )

    c2.metric(
        "After Failure",
        f"{scenario_total} MW"
    )

    c3.metric(
        "Supply Reduction",
        f"{supply_difference} MW"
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
        f"Normal Unserved Electricity: {normal_unserved} MW"
    )

    st.write(
        f"Failure Scenario Unserved Electricity: "
        f"{failure_unserved} MW"
    )

    st.subheader("💡 Counterfactual Analysis Result")

    if supply_difference > 0:

        st.warning(
            f"The selected failure causes "
            f"{supply_difference} MW electricity loss."
        )

    else:

        st.success(
            "The power grid maintains electricity supply "
            "despite the selected component failure."
        )


st.divider()


# ==========================================
# 12. AI-BASED EMERGENCY RESTORATION
# ==========================================

st.header("🚑 AI-Based Emergency Restoration")

st.write(
    "The system evaluates possible transmission line repairs "
    "and recommends the best restoration action."
)

if st.button("🚑 Find Best Restoration Strategy"):

    (
        failed_grid,
        failed_supply,
        failed_loads,
        failure_log
    ) = predict_cascading_failure(selected_component)

    current_supply = sum(failed_supply.values())

    current_unserved = total_demand - current_supply

    original_grid = create_power_grid()

    failed_edges = [

        (u, v, data["capacity"])

        for u, v, data in original_grid.edges(data=True)

        if not failed_grid.has_edge(u, v)

    ]

    restoration_options = []

    for u, v, capacity in failed_edges:

        test_grid = failed_grid.copy()

        test_grid.add_edge(
            u,
            v,
            capacity=capacity
        )

        test_supply, test_loads = calculate_power(
            test_grid
        )

        restored_total = sum(test_supply.values())

        overloaded_lines = []

        for edge, load in test_loads.items():

            if not test_grid.has_edge(*edge):
                continue

            line_capacity = test_grid[
                edge[0]
            ][
                edge[1]
            ]["capacity"]

            if load > line_capacity:

                overloaded_lines.append(
                    f"{edge[0]} - {edge[1]}"
                )

        improvement = restored_total - current_supply

        restoration_options.append({

            "Repair Action": f"{u} - {v}",

            "Electricity Supplied (MW)": restored_total,

            "Supply Improvement (MW)": improvement,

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
        "Current Supply",
        f"{current_supply} MW"
    )

    c2.metric(
        "Unserved Electricity",
        f"{current_unserved} MW"
    )

    c3.metric(
        "Failed Components",
        len(failed_edges)
    )

    if restoration_options:

        restoration_options.sort(

            key=lambda x: (
                -x["Electricity Supplied (MW)"],
                x["Overloaded Lines"],
                -x["Supply Improvement (MW)"]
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

        st.subheader("🏆 Recommended Restoration Action")

        st.success(
            f"Recommended Repair: "
            f"{best_action['Repair Action']}"
        )

        st.write(
            f"Expected Electricity Supply: "
            f"{best_action['Electricity Supplied (MW)']} MW"
        )

        st.write(
            f"Expected Improvement: "
            f"{best_action['Supply Improvement (MW)']} MW"
        )

        st.write(
            f"Remaining Overloaded Lines: "
            f"{best_action['Overloaded Lines']}"
        )

        if best_action["Overloaded Lines"] == 0:

            st.info(
                "The recommended repair produces no "
                "capacity violations in this simplified model."
            )

        else:

            st.warning(
                "The recommended repair still has "
                "transmission line capacity violations."
            )

        st.subheader("📈 Restoration Strategy Comparison")

        chart_df = restoration_df.set_index(
            "Repair Action"
        )

        st.bar_chart(
            chart_df["Electricity Supplied (MW)"]
        )

        st.subheader("🚦 Expected Restoration Status")

        if (
            best_action["Electricity Supplied (MW)"] == total_demand
            and best_action["Overloaded Lines"] == 0
        ):

            st.success(
                "Full electricity demand can be restored "
                "with the recommended repair!"
            )

        else:

            st.warning(
                "Additional restoration actions are required "
                "to restore the complete grid."
            )

    else:

        st.warning(
            "No failed transmission lines were found "
            "for restoration analysis."
        )

    st.caption(
        "Restoration recommendations use a simplified "
        "simulated power grid and are not real-world "
        "grid switching instructions."
    )


st.divider()


# ==========================================
# 13. AI-BASED TRANSMISSION LINE FAILURE PREDICTION
# ==========================================

st.header("🤖 AI-Based Transmission Line Failure Prediction")

st.write(
    "The Random Forest model predicts transmission line "
    "failure risk using load utilization, capacity, "
    "power flow and previous failure history."
)

if model_loaded:

    st.subheader("⚙️ Transmission Line Parameters")

    col1, col2 = st.columns(2)

    with col1:

        utilization = st.slider(
            "Load Utilization (%)",
            min_value=20,
            max_value=100,
            value=75
        )

        capacity = st.selectbox(
            "Transmission Line Capacity (MW)",
            [50, 60, 70, 100],
            index=3
        )

    with col2:

        previous_failure = st.selectbox(
            "Previous Failure History",
            [0, 1],
            format_func=lambda x: (
                "Yes" if x == 1 else "No"
            )
        )

        power_flow = capacity * utilization / 100

        st.metric(
            "Calculated Power Flow",
            f"{power_flow:.2f} MW"
        )

    # --------------------------------------
    # INDIVIDUAL AI PREDICTION
    # --------------------------------------

    if st.button("🤖 Predict Transmission Line Failure"):

        prediction, probability = predict_failure(
            utilization,
            capacity,
            previous_failure
        )

        failure_probability = probability * 100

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

            st.error("⚠️ HIGH FAILURE RISK DETECTED!")

            st.warning(
                "The AI model predicts a high failure risk "
                "for this transmission line."
            )

            st.write(
                "Recommended Action: Inspect the transmission "
                "line and consider preventive maintenance."
            )

        else:

            st.success("✅ TRANSMISSION LINE IS STABLE")

            st.info(
                "The AI model predicts a low failure risk "
                "under the supplied conditions."
            )

        st.subheader("📈 Failure Risk Probability")

        st.progress(
            min(1.0, max(0.0, probability))
        )

        st.write(
            f"Predicted Failure Risk: "
            f"{failure_probability:.2f}%"
        )

    # --------------------------------------
    # AI-GUIDED CASCADING FAILURE
    # --------------------------------------

    st.divider()

    st.subheader("⚡ AI-Guided Cascading Failure Simulation")

    st.write(
        "The AI model evaluates transmission line failure risk. "
        "If high risk is detected, the system initiates "
        "the selected component failure simulation."
    )

    if st.button("⚡ Run AI-Guided Simulation"):

        ai_prediction, ai_probability = predict_failure(
            utilization,
            capacity,
            previous_failure
        )

        st.subheader("🤖 AI Decision")

        st.metric(
            "Predicted Failure Probability",
            f"{ai_probability * 100:.2f}%"
        )

        if ai_prediction == 1:

            st.error("⚠️ AI PREDICTED HIGH FAILURE RISK!")

            (
                ai_grid,
                ai_supply,
                ai_loads,
                ai_log
            ) = predict_cascading_failure(
                selected_component
            )

            total_ai_supply = sum(ai_supply.values())

            ai_unserved = total_demand - total_ai_supply

            c1, c2, c3 = st.columns(3)

            c1.metric(
                "Total Demand",
                f"{total_demand} MW"
            )

            c2.metric(
                "Electricity Supplied",
                f"{total_ai_supply} MW"
            )

            c3.metric(
                "Unserved Electricity",
                f"{ai_unserved} MW"
            )

            st.subheader("⚠️ Failure Propagation Log")

            for event in ai_log:
                st.error(event)

            st.subheader("🏙️ Area-wise Electricity Supply")

            for area, value in ai_supply.items():

                st.write(
                    f"{area}: {value} MW / {demand[area]} MW"
                )

            st.subheader("🔌 AI-Guided Updated Grid")

            draw_grid(
                ai_grid,
                "AI-Guided Power Grid After Failure"
            )

            st.subheader("🚦 Final AI Simulation Status")

            if ai_unserved > 0:

                st.warning(
                    f"{ai_unserved} MW electricity demand is unserved."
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
        "The AI-guided simulation uses synthetic training data "
        "and a simplified power grid model. It is not a "
        "real-world grid safety or switching system."
    )

else:

    st.warning(
        "AI prediction features are disabled because "
        "failure_model.pkl is missing."
    )

    st.info(
        "Run the failure_prediction.py file first "
        "to generate the trained model."
    )


# ==========================================
# 14. PROJECT FOOTER
# ==========================================

st.divider()

st.caption(
    "⚡ AI-Driven Counterfactual Digital Twin | "
    "Power Grid Simulation Project"
)
