
import networkx as nx
import pandas as pd
import joblib
import matplotlib.pyplot as plt


# ==========================================
# 1. CREATE THE POWER GRID
# ==========================================

def create_power_grid():

    grid = nx.Graph()

    grid.add_node("Power Station", type="Generator")
    grid.add_node("Substation A", type="Substation")
    grid.add_node("Substation B", type="Substation")
    grid.add_node("Substation C", type="Substation")

    grid.add_node("Area 1", type="Consumer", demand=30)
    grid.add_node("Area 2", type="Consumer", demand=35)
    grid.add_node("Area 3", type="Consumer", demand=25)

    grid.add_edge("Power Station", "Substation A", capacity=100)
    grid.add_edge("Power Station", "Substation B", capacity=100)
    grid.add_edge("Substation A", "Substation B", capacity=60)
    grid.add_edge("Substation A", "Area 1", capacity=50)
    grid.add_edge("Substation B", "Substation C", capacity=70)
    grid.add_edge("Substation C", "Area 2", capacity=50)
    grid.add_edge("Substation C", "Area 3", capacity=50)

    grid.graph["original_edges"] = {
        (u, v): data.copy()
        for u, v, data in grid.edges(data=True)
    }

    return grid


# ==========================================
# 2. CALCULATE ELECTRICITY SUPPLY
# ==========================================

def calculate_power_flow(grid):

    network = nx.DiGraph()
    network.add_nodes_from(grid.nodes())

    for u, v, data in grid.edges(data=True):

        capacity = data["capacity"]

        network.add_edge(u, v, capacity=capacity)
        network.add_edge(v, u, capacity=capacity)

    source = "Grid Source"
    demand_point = "Total Electricity Demand"

    network.add_node(source)
    network.add_node(demand_point)

    network.add_edge(source, "Power Station", capacity=120)

    for node, data in grid.nodes(data=True):

        if data.get("type") == "Consumer":

            network.add_edge(
                node,
                demand_point,
                capacity=data["demand"]
            )

    return nx.maximum_flow(network, source, demand_point)


# ==========================================
# 3. TRANSMISSION LINE FLOW
# ==========================================

def get_line_flow(flow_details, u, v):

    forward = flow_details.get(u, {}).get(v, 0)
    backward = flow_details.get(v, {}).get(u, 0)

    return abs(forward - backward)


# ==========================================
# 4. MAXIMUM GRID UTILIZATION
# ==========================================

def get_max_grid_utilization(grid):

    _, flow_details = calculate_power_flow(grid)

    maximum = 0

    for u, v, data in grid.edges(data=True):

        capacity = data["capacity"]

        if capacity <= 0:
            continue

        line_flow = get_line_flow(flow_details, u, v)

        utilization = line_flow / capacity * 100

        maximum = max(maximum, utilization)

    return maximum


# ==========================================
# 5. DISPLAY GRID STATUS
# ==========================================

def display_grid_status(grid):

    total_demand = sum(
        data["demand"]
        for _, data in grid.nodes(data=True)
        if data.get("type") == "Consumer"
    )

    served, flow_details = calculate_power_flow(grid)

    unserved = total_demand - served

    print("\n========== POWER GRID STATUS ==========")

    print("Power station capacity: 120 MW")
    print("Total electricity demand:", total_demand, "MW")
    print("Electricity supplied:", served, "MW")
    print("Unserved electricity:", unserved, "MW")

    print("\nAREA-WISE ELECTRICITY STATUS")

    for area, data in grid.nodes(data=True):

        if data.get("type") == "Consumer":

            demand = data["demand"]

            supplied = flow_details.get(area, {}).get(
                "Total Electricity Demand", 0
            )

            print(
                area,
                "| Demand:", demand, "MW",
                "| Supplied:", supplied, "MW",
                "| Unserved:", demand - supplied, "MW"
            )

    print("\nTRANSMISSION LINE STATUS")

    for u, v, data in grid.edges(data=True):

        line_flow = get_line_flow(flow_details, u, v)

        utilization = line_flow / data["capacity"] * 100

        status = (
            "HIGH UTILIZATION"
            if utilization >= 85
            else "NORMAL"
        )

        print(
            u, "->", v,
            "| Flow:", line_flow, "MW",
            "| Capacity:", data["capacity"], "MW",
            "| Utilization:", round(utilization, 2), "%",
            "|", status
        )

    return served, unserved


# ==========================================
# 6. AI-BASED FAILURE PREDICTION
# ==========================================

def predict_grid_failure(grid, temperature=30, voltage=220, age=10):

    print("\n========== AI FAILURE PREDICTION ==========")

    try:

        model = joblib.load("failure_model.pkl")

        total_demand = sum(
            data["demand"]
            for _, data in grid.nodes(data=True)
            if data.get("type") == "Consumer"
        )

        utilization = total_demand / 120 * 100

        input_data = pd.DataFrame([{
            "Load": utilization,
            "Temperature": temperature,
            "Voltage": voltage,
            "Age": age
        }])

        prediction = model.predict(input_data)

        print("\nPOWER GRID CONDITIONS")
        print("Total demand:", total_demand, "MW")
        print("Grid utilization:", round(utilization, 2), "%")
        print("Temperature:", temperature)
        print("Voltage:", voltage)
        print("Transmission line age:", age, "years")

        print("\nAI PREDICTION RESULT")

        print(
            "WARNING: High Failure Risk Detected!"
            if prediction[0] == 1
            else "Power Grid Status: Normal"
        )

        if hasattr(model, "predict_proba"):

            probabilities = model.predict_proba(input_data)[0]
            classes = list(model.classes_)

            if 1 in classes:

                probability = probabilities[classes.index(1)]

                print(
                    "Predicted Failure Probability:",
                    round(probability * 100, 2), "%"
                )

        return int(prediction[0])

    except FileNotFoundError:

        print("WARNING: failure_model.pkl not found.")
        print("AI prediction skipped. Other simulations can continue.")

    except Exception as error:

        print("AI prediction could not be completed:", error)

    return None


# ==========================================
# 7. SINGLE TRANSMISSION FAILURE
# ==========================================

def simulate_grid_failure(grid, failed_line):

    print("\n========== SINGLE FAILURE SIMULATION ==========")

    if not grid.has_edge(*failed_line):

        print("ERROR: Transmission line does not exist.")
        return grid

    print("Failed transmission line:", failed_line)

    grid.remove_edge(*failed_line)

    print("\nRecalculating electricity supply...")

    display_grid_status(grid)

    print("\nSingle failure simulation completed!")

    return grid


# ==========================================
# 8. CASCADING FAILURE SIMULATION
# ==========================================

def simulate_cascading_failure(grid, failed_line):

    print("\n========== CASCADING FAILURE SIMULATION ==========")

    failed_lines = []

    if not grid.has_edge(*failed_line):

        print("ERROR: Transmission line does not exist.")
        return grid, failed_lines

    print("Initial failed line:", failed_line)

    grid.remove_edge(*failed_line)
    failed_lines.append(failed_line)

    round_number = 1
    trip_threshold = 80

    while True:

        _, flow_details = calculate_power_flow(grid)

        high_load_lines = []

        for u, v, data in grid.edges(data=True):

            line_flow = get_line_flow(flow_details, u, v)

            utilization = line_flow / data["capacity"] * 100

            if utilization > trip_threshold:

                high_load_lines.append((utilization, u, v))

        if not high_load_lines:
            break

        high_load_lines.sort(reverse=True)

        utilization, u, v = high_load_lines[0]

        print("\nCascading Round:", round_number)
        print("Additional line tripped:", u, "->", v)
        print("Line utilization:", round(utilization, 2), "%")

        grid.remove_edge(u, v)
        failed_lines.append((u, v))

        round_number += 1

    print("\n========== FINAL GRID CONDITION ==========")

    display_grid_status(grid)

    print("\n========== FAILURE SUMMARY ==========")

    print("Total failed lines:", len(failed_lines))

    for line in failed_lines:
        print(line)

    print("\nCascading failure simulation completed!")

    return grid, failed_lines


# ==========================================
# 9. COUNTERFACTUAL DIGITAL TWIN ANALYSIS
# ==========================================

def simulate_counterfactual_analysis(grid, failed_line):

    print("\n========== COUNTERFACTUAL DIGITAL TWIN ==========")

    total_demand = sum(
        data["demand"]
        for _, data in grid.nodes(data=True)
        if data.get("type") == "Consumer"
    )

    normal_supply, normal_flow = calculate_power_flow(grid)

    if not grid.has_edge(*failed_line):

        print("ERROR: Transmission line does not exist.")
        return grid.copy(), []

    single_grid = grid.copy()
    single_grid.remove_edge(*failed_line)

    single_supply, single_flow = calculate_power_flow(single_grid)

    cascading_grid, failed_lines = simulate_cascading_failure(
        grid.copy(), failed_line
    )

    cascade_supply, cascade_flow = calculate_power_flow(cascading_grid)

    print("\n========== THREE SCENARIO COMPARISON ==========")

    print("\nSCENARIO 1: NORMAL CONDITION")
    print("Electricity supplied:", normal_supply, "MW")
    print("Unserved electricity:", total_demand - normal_supply, "MW")

    print("\nSCENARIO 2: SINGLE LINE FAILURE")
    print("Electricity supplied:", single_supply, "MW")
    print("Unserved electricity:", total_demand - single_supply, "MW")

    print("\nSCENARIO 3: CASCADING FAILURE")
    print("Failed lines:", failed_lines)
    print("Electricity supplied:", cascade_supply, "MW")
    print("Unserved electricity:", total_demand - cascade_supply, "MW")

    single_loss = normal_supply - single_supply
    cascade_loss = normal_supply - cascade_supply

    print("\n========== COUNTERFACTUAL IMPACT ==========")

    print("Supply loss after single failure:", single_loss, "MW")
    print("Supply loss after cascading failure:", cascade_loss, "MW")

    if normal_supply > 0:

        print(
            "Single-failure supply reduction:",
            round(single_loss / normal_supply * 100, 2), "%"
        )

        print(
            "Cascading-failure supply reduction:",
            round(cascade_loss / normal_supply * 100, 2), "%"
        )

    print("\n========== AREA-WISE CASCADING IMPACT ==========")

    for area, data in grid.nodes(data=True):

        if data.get("type") == "Consumer":

            normal_area = normal_flow.get(area, {}).get(
                "Total Electricity Demand", 0
            )

            single_area = single_flow.get(area, {}).get(
                "Total Electricity Demand", 0
            )

            cascade_area = cascade_flow.get(area, {}).get(
                "Total Electricity Demand", 0
            )

            print(
                area,
                "| Normal:", normal_area, "MW",
                "| Single Failure:", single_area, "MW",
                "| Cascade:", cascade_area, "MW",
                "| Cascade Loss:", normal_area - cascade_area, "MW"
            )

    scenarios = [
        "Normal Condition",
        "Single Failure",
        "Cascading Failure"
    ]

    supplied = [
        normal_supply,
        single_supply,
        cascade_supply
    ]

    unserved = [
        total_demand - value for value in supplied
    ]

    x = range(len(scenarios))

    plt.figure(figsize=(10, 6))

    plt.bar(x, supplied, label="Electricity Supplied")
    plt.bar(
        x,
        unserved,
        bottom=supplied,
        label="Unserved Electricity"
    )

    plt.xticks(list(x), scenarios)
    plt.ylabel("Electricity (MW)")
    plt.title("Counterfactual Scenario Comparison")
    plt.legend()
    plt.tight_layout()
    plt.savefig("counterfactual_comparison.png")
    plt.show()
    plt.close()

    return cascading_grid, failed_lines


# ==========================================
# 10. EMERGENCY RESPONSE OPTIMIZATION
# ==========================================

def emergency_response_optimization(grid, failed_lines):

    print("\n========== EMERGENCY RESPONSE OPTIMIZATION ==========")

    served, flow_details = calculate_power_flow(grid)

    total_demand = sum(
        data["demand"]
        for _, data in grid.nodes(data=True)
        if data.get("type") == "Consumer"
    )

    affected_areas = []

    for area, data in grid.nodes(data=True):

        if data.get("type") == "Consumer":

            demand = data["demand"]

            supplied = flow_details.get(area, {}).get(
                "Total Electricity Demand", 0
            )

            shortage = demand - supplied

            if shortage > 0:

                affected_areas.append({
                    "area": area,
                    "demand": demand,
                    "supplied": supplied,
                    "shortage": shortage
                })

    print("\nTOTAL DEMAND:", total_demand, "MW")
    print("TOTAL SUPPLY:", served, "MW")
    print("TOTAL SHORTAGE:", total_demand - served, "MW")

    if not affected_areas:

        print("\nNo affected areas detected.")
        return

    affected_areas.sort(
        key=lambda item: item["shortage"],
        reverse=True
    )

    print("\n========== AFFECTED AREAS ==========")

    for area in affected_areas:

        print(
            area["area"],
            "| Demand:", area["demand"], "MW",
            "| Supplied:", area["supplied"], "MW",
            "| Shortage:", area["shortage"], "MW"
        )

    print("\n========== EMERGENCY PRIORITY ==========")

    for index, area in enumerate(affected_areas, start=1):

        print(
            "Priority", index, ":",
            area["area"],
            "| Shortage:", area["shortage"], "MW"
        )

    print("\n========== RESTORATION RECOMMENDATIONS ==========")

    for line in failed_lines:

        print("Repair transmission line:", line[0], "->", line[1])

    print("\nHighest priority area:", affected_areas[0]["area"])


# ==========================================
# 11. POWER GRID VISUALIZATION
# ==========================================

def visualize_grid(grid, failed_lines=None):

    print("\n========== POWER GRID VISUALIZATION ==========")

    if failed_lines is None:
        failed_lines = []

    pos = {
        "Power Station": (0, 2),
        "Substation A": (2, 3),
        "Substation B": (2, 1),
        "Substation C": (4, 1),
        "Area 1": (4, 3),
        "Area 2": (6, 2),
        "Area 3": (6, 0)
    }

    fig, ax = plt.subplots(figsize=(12, 7))

    node_colors = []

    for node in grid.nodes():

        node_type = grid.nodes[node].get("type")

        if node_type == "Generator":
            node_colors.append("gold")
        elif node_type == "Substation":
            node_colors.append("skyblue")
        else:
            node_colors.append("lightgreen")

    nx.draw_networkx_edges(
        grid, pos,
        edge_color="green",
        width=2,
        ax=ax
    )

    # Display failed lines only if they are not restored.
    for u, v in failed_lines:

        if grid.has_edge(u, v):
            continue

        midpoint_x = (pos[u][0] + pos[v][0]) / 2
        midpoint_y = (pos[u][1] + pos[v][1]) / 2

        ax.plot(
            [pos[u][0], pos[v][0]],
            [pos[u][1], pos[v][1]],
            color="red",
            linestyle="dashed",
            linewidth=3
        )

        ax.text(
            midpoint_x,
            midpoint_y,
            "FAILED",
            color="red",
            fontsize=9,
            fontweight="bold",
            ha="center",
            bbox=dict(facecolor="white", alpha=0.8)
        )

    nx.draw_networkx_nodes(
        grid, pos,
        node_color=node_colors,
        node_size=2200,
        ax=ax
    )

    nx.draw_networkx_labels(
        grid, pos,
        font_size=8,
        font_weight="bold",
        ax=ax
    )

    nx.draw_networkx_edge_labels(
        grid, pos,
        edge_labels=nx.get_edge_attributes(grid, "capacity"),
        font_size=8,
        ax=ax
    )

    from matplotlib.lines import Line2D

    legend_items = [
        Line2D(
            [0], [0], marker="o", color="w",
            markerfacecolor="gold", markersize=12,
            label="Power Station"
        ),
        Line2D(
            [0], [0], marker="o", color="w",
            markerfacecolor="skyblue", markersize=12,
            label="Substation"
        ),
        Line2D(
            [0], [0], marker="o", color="w",
            markerfacecolor="lightgreen", markersize=12,
            label="Consumer Area"
        ),
        Line2D(
            [0], [0], color="green",
            linewidth=2, label="Working Line"
        ),
        Line2D(
            [0], [0], color="red",
            linestyle="dashed", linewidth=3,
            label="Failed Line"
        )
    ]

    ax.legend(handles=legend_items, loc="upper right")

    ax.set_title(
        "AI-Driven Digital Twin - Power Grid Network",
        fontsize=14
    )

    ax.axis("off")
    plt.tight_layout()

    filename = (
        "damaged_power_grid.png"
        if any(not grid.has_edge(u, v) for u, v in failed_lines)
        else "power_grid.png"
    )

    plt.savefig(filename)
    plt.show()
    plt.close(fig)


# ==========================================
# 12. INTELLIGENT RESTORATION OPTIMIZATION
# ==========================================

def intelligent_restoration_optimization(grid, failed_lines):

    print("\n========== INTELLIGENT RESTORATION OPTIMIZATION ==========")

    original_edges = grid.graph.get("original_edges", {})

    restored_lines = []

    remaining = [
        line for line in failed_lines
        if not grid.has_edge(*line)
    ]

    initial_supply, _ = calculate_power_flow(grid)
    current_supply = initial_supply

    total_demand = sum(
        data["demand"]
        for _, data in grid.nodes(data=True)
        if data.get("type") == "Consumer"
    )

    print("Initial electricity supply:", initial_supply, "MW")
    print("Total failed lines:", len(remaining))

    restoration_round = 1
    safe_limit = 90

    while remaining and current_supply < total_demand:

        candidates = []

        print(
            "\n========== RESTORATION ROUND",
            restoration_round,
            "=========="
        )

        for line in remaining:

            u, v = line

            edge_data = original_edges.get(
                (u, v),
                original_edges.get((v, u))
            )

            if edge_data is None:
                continue

            grid.add_edge(u, v, **edge_data)

            test_supply, _ = calculate_power_flow(grid)

            max_utilization = get_max_grid_utilization(grid)

            benefit = test_supply - current_supply

            print("\nTesting line:", u, "->", v)
            print("Expected supply:", test_supply, "MW")
            print("Additional supply:", benefit, "MW")
            print("Maximum utilization:", round(max_utilization, 2), "%")

            grid.remove_edge(u, v)

            if max_utilization <= safe_limit:

                candidates.append({
                    "line": line,
                    "supply": test_supply,
                    "utilization": max_utilization,
                    "benefit": benefit
                })

                print("Status: SAFE RESTORATION OPTION")

            else:
                print("Status: UNSAFE RESTORATION OPTION")

        if not candidates:

            print("\nNo more safe restoration options available.")
            break

        candidates.sort(
            key=lambda item: (
                item["benefit"],
                -item["utilization"]
            ),
            reverse=True
        )

        best = candidates[0]

        selected_line = best["line"]
        u, v = selected_line

        edge_data = original_edges.get(
            (u, v),
            original_edges.get((v, u))
        )

        grid.add_edge(u, v, **edge_data)

        current_supply, _ = calculate_power_flow(grid)

        restored_lines.append(selected_line)
        remaining.remove(selected_line)

        print("\n========== OPTIMAL REPAIR SELECTED ==========")
        print("Selected line:", u, "->", v)
        print("Additional supply:", best["benefit"], "MW")
        print("Total electricity supplied:", current_supply, "MW")
        print("Restoration accepted!")

        restoration_round += 1

    final_supply, _ = calculate_power_flow(grid)

    print("\n========== RESTORATION SUMMARY ==========")

    print("Initial supply:", initial_supply, "MW")
    print("Final supply:", final_supply, "MW")
    print("Additional supply restored:", final_supply - initial_supply, "MW")

    print("\nRESTORATION PRIORITY ORDER")

    for index, line in enumerate(restored_lines, start=1):

        print(
            "Priority", index, ":",
            line[0], "->", line[1]
        )

    print("\nRemaining failed lines:", remaining)
    print("Successfully restored lines:", len(restored_lines))

    print("\n========== FINAL GRID CONDITION ==========")

    display_grid_status(grid)

    return grid, restored_lines, remaining


# ==========================================
# 13. RESTORATION PERFORMANCE COMPARISON
# ==========================================

def restoration_performance_comparison(
        power_grid, cascading_grid, restored_grid):

    print("\n========== RESTORATION PERFORMANCE COMPARISON ==========")

    normal_supply, _ = calculate_power_flow(power_grid)
    damaged_supply, _ = calculate_power_flow(cascading_grid)
    restored_supply, _ = calculate_power_flow(restored_grid)

    normal_demand = sum(
        data["demand"]
        for _, data in power_grid.nodes(data=True)
        if data.get("type") == "Consumer"
    )

    lost_power = normal_supply - damaged_supply
    recovered_power = restored_supply - damaged_supply

    recovery_percentage = (
        recovered_power / lost_power * 100
        if lost_power > 0 else 0
    )

    print("Normal Power Supply:", normal_supply, "MW")
    print("Supply After Failure:", damaged_supply, "MW")
    print("Supply After Restoration:", restored_supply, "MW")
    print("Total Power Demand:", normal_demand, "MW")
    print("Power Lost:", lost_power, "MW")
    print("Power Recovered:", recovered_power, "MW")
    print("Restoration Efficiency:", round(recovery_percentage, 2), "%")

    if restored_supply >= normal_demand:
        print("Status: FULL POWER RESTORATION")
    elif restored_supply > damaged_supply:
        print("Status: PARTIAL POWER RESTORATION")
    else:
        print("Status: RESTORATION NOT ACHIEVED")

    labels = [
        "Normal Grid",
        "After Failure",
        "After Restoration"
    ]

    supplies = [
        normal_supply,
        damaged_supply,
        restored_supply
    ]

    plt.figure(figsize=(9, 5))
    plt.bar(labels, supplies)

    plt.title("Power Grid Restoration Performance")
    plt.xlabel("Grid Condition")
    plt.ylabel("Electricity Supplied (MW)")

    plt.tight_layout()
    plt.savefig("restoration_performance.png")
    plt.show()
    plt.close()


# ==========================================
# 14. RESTORATION ANALYTICS
# ==========================================

def restoration_analytics(
        original_grid,
        damaged_grid,
        restored_grid,
        failed_lines,
        restored_lines,
        remaining_lines):

    print("\n========== RESTORATION ANALYTICS ==========")

    total_demand = sum(
        data["demand"]
        for _, data in original_grid.nodes(data=True)
        if data.get("type") == "Consumer"
    )

    original_supply, _ = calculate_power_flow(original_grid)
    damaged_supply, _ = calculate_power_flow(damaged_grid)
    restored_supply, _ = calculate_power_flow(restored_grid)

    total_failed = len(failed_lines)
    total_restored = len(restored_lines)
    total_remaining = len(remaining_lines)

    power_loss = original_supply - damaged_supply

    power_recovered = restored_supply - damaged_supply

    recovery_percentage = (
        power_recovered / power_loss * 100
        if power_loss > 0 else 0
    )

    restoration_success = (
        total_restored / total_failed * 100
        if total_failed > 0 else 0
    )

    reliability_before = (
        damaged_supply / total_demand * 100
        if total_demand > 0 else 0
    )

    reliability_after = (
        restored_supply / total_demand * 100
        if total_demand > 0 else 0
    )

    print("\nGRID PERFORMANCE")

    print("Total electricity demand:", total_demand, "MW")
    print("Original supply:", original_supply, "MW")
    print("Supply after failure:", damaged_supply, "MW")
    print("Supply after restoration:", restored_supply, "MW")

    print("\nFAILURE ANALYSIS")

    print("Total failed lines:", total_failed)
    print("Successfully restored lines:", total_restored)
    print("Remaining damaged lines:", total_remaining)

    print("\nPOWER RECOVERY ANALYSIS")

    print("Power lost:", power_loss, "MW")
    print("Power recovered:", power_recovered, "MW")

    print(
        "Power recovery percentage:",
        round(recovery_percentage, 2), "%"
    )

    print(
        "Restoration success rate:",
        round(restoration_success, 2), "%"
    )

    print("\nGRID RELIABILITY")

    print(
        "Reliability before restoration:",
        round(reliability_before, 2), "%"
    )

    print(
        "Reliability after restoration:",
        round(reliability_after, 2), "%"
    )

    print("\nOVERALL PERFORMANCE")

    if restored_supply >= total_demand:
        print("Result: Excellent - Full electricity restored")

    elif restored_supply > damaged_supply:
        print("Result: Good - Partial electricity restored")

    else:
        print("Result: Poor - No improvement in electricity supply")

    # Save analytics report

    report = pd.DataFrame({
        "Metric": [
            "Total Demand",
            "Original Supply",
            "Damaged Supply",
            "Restored Supply",
            "Power Lost",
            "Power Recovered",
            "Total Failed Lines",
            "Restored Lines",
            "Remaining Failed Lines",
            "Power Recovery Percentage",
            "Restoration Success Rate",
            "Reliability Before Restoration",
            "Reliability After Restoration"
        ],

        "Value": [
            total_demand,
            original_supply,
            damaged_supply,
            restored_supply,
            power_loss,
            power_recovered,
            total_failed,
            total_restored,
            total_remaining,
            round(recovery_percentage, 2),
            round(restoration_success, 2),
            round(reliability_before, 2),
            round(reliability_after, 2)
        ]
    })

    report.to_csv("restoration_analytics.csv", index=False)

    print("\nAnalytics report saved as restoration_analytics.csv")

    print("\nRestoration analytics completed!")


# ==========================================
# 15. MAIN PROGRAM EXECUTION
# ==========================================

def main():

    print("\n")
    print("==============================================")
    print(" AI-DRIVEN COUNTERFACTUAL DIGITAL TWIN")
    print(" POWER GRID SIMULATION PROJECT")
    print("==============================================")

    # Create original grid
    power_grid = create_power_grid()

    print("\n========== INITIAL POWER GRID CONDITION ==========")

    display_grid_status(power_grid)

    # AI failure prediction
    predict_grid_failure(power_grid)

    # Select transmission line for failure simulation
    failed_line = ("Power Station", "Substation A")

    # Single failure simulation on a separate copy
    single_failure_grid = power_grid.copy()

    simulate_grid_failure(
        single_failure_grid,
        failed_line
    )

    # Counterfactual and cascading failure analysis
    cascading_grid, failed_lines = simulate_counterfactual_analysis(
        power_grid,
        failed_line
    )

    # Emergency response optimization
    emergency_response_optimization(
        cascading_grid,
        failed_lines
    )

    # Visualize damaged grid
    visualize_grid(
        cascading_grid,
        failed_lines
    )

    # Intelligent restoration
    restored_grid, restored_lines, remaining_lines = (
        intelligent_restoration_optimization(
            cascading_grid.copy(),
            failed_lines
        )
    )

    # Visualize restored grid
    visualize_grid(
        restored_grid,
        failed_lines
    )

    # Compare normal, damaged and restored grids
    restoration_performance_comparison(
        power_grid,
        cascading_grid,
        restored_grid
    )

    # Restoration analytics
    restoration_analytics(
        power_grid,
        cascading_grid,
        restored_grid,
        failed_lines,
        restored_lines,
        remaining_lines
    )

    print("\n==============================================")
    print("       PROJECT SIMULATION COMPLETED")
    print("==============================================")


# ==========================================
# 16. START PROGRAM
# ==========================================

if __name__ == "__main__":
    main()
