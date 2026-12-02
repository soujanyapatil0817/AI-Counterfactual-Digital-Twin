
import networkx as nx

def create_improved_grid():

    grid = nx.DiGraph()

    grid.add_edge("Power Station", "Substation A", capacity=100)
    grid.add_edge("Power Station", "Substation B", capacity=100)

    grid.add_edge("Substation A", "Substation B", capacity=60)
    grid.add_edge("Substation B", "Substation C", capacity=70)

    grid.add_edge("Substation A", "Area 1", capacity=50)
    grid.add_edge("Substation C", "Area 2", capacity=50)
    grid.add_edge("Substation C", "Area 3", capacity=50)

    return grid


def calculate_improved_flow():

    grid = create_improved_grid()

    grid.add_edge("SUPER_SOURCE", "Power Station", capacity=120)

    grid.add_edge("Area 1", "SUPER_SINK", capacity=30)
    grid.add_edge("Area 2", "SUPER_SINK", capacity=35)
    grid.add_edge("Area 3", "SUPER_SINK", capacity=25)

    flow_value, flow_dict = nx.maximum_flow(
        grid,
        "SUPER_SOURCE",
        "SUPER_SINK",
        capacity="capacity"
    )

    print("\n========== POWER GRID ANALYSIS ==========")
    print("Total Power Supplied:", flow_value, "MW")

    print("\nTRANSMISSION LINE ANALYSIS")

    for node, connections in flow_dict.items():

        for destination, flow in connections.items():

            if node in ["SUPER_SOURCE", "SUPER_SINK"]:
                continue

            if destination in ["SUPER_SOURCE", "SUPER_SINK"]:
                continue

            capacity = grid[node][destination]["capacity"]

            utilization = (flow / capacity) * 100

            if utilization >= 100:
                status = "OVERLOADED"
            elif utilization >= 80:
                status = "HIGH LOAD"
            else:
                status = "NORMAL"

            print(
                f"\n{node} -> {destination}"
                f"\nFlow: {flow} MW"
                f"\nCapacity: {capacity} MW"
                f"\nUtilization: {utilization:.2f}%"
                f"\nStatus: {status}"
            )

    print("\nPOWER GRID ANALYSIS COMPLETED!")


calculate_improved_flow()
