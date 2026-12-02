
import networkx as nx


def create_power_grid():

    grid = nx.Graph()

    # Add power grid stations
    grid.add_nodes_from([
        "Power Station",
        "Substation A",
        "Substation B",
        "Substation C",
        "Area 1",
        "Area 2",
        "Area 3"
    ])

    # Add transmission lines with capacity and initial flow
    grid.add_edge("Power Station", "Substation A",
                  capacity=100, flow=80)

    grid.add_edge("Power Station", "Substation B",
                  capacity=100, flow=40)

    grid.add_edge("Substation A", "Substation B",
                  capacity=60, flow=30)

    grid.add_edge("Substation A", "Area 1",
                  capacity=50, flow=30)

    grid.add_edge("Substation B", "Substation C",
                  capacity=70, flow=50)

    grid.add_edge("Substation C", "Area 2",
                  capacity=50, flow=30)

    grid.add_edge("Substation C", "Area 3",
                  capacity=50, flow=20)

    return grid


def redistribute_load(grid, source, destination, load):

    try:
        # Find an alternative path
        path = nx.shortest_path(
            grid,
            source=source,
            target=destination
        )

        print("Alternative path found:", path)

        # Transfer load through the alternative path
        for i in range(len(path) - 1):

            u = path[i]
            v = path[i + 1]

            grid[u][v]["flow"] += load

        return True

    except nx.NetworkXNoPath:

        print("No alternative path available!")
        print("Load could not be supplied:", load)

        return False


def simulate_cascading_failure(grid, failed_line):

    print("\n========== CASCADING FAILURE SIMULATION ==========")

    failed_edges = []
    unserved_load = 0

    if not grid.has_edge(*failed_line):

        print("Invalid transmission line!")
        return

    # Step 1: Initial line failure
    initial_load = grid[failed_line[0]][failed_line[1]]["flow"]

    grid.remove_edge(*failed_line)

    failed_edges.append(failed_line)

    print("\nInitial failed line:", failed_line)

    # Step 2: Redistribute the interrupted load
    print("\nRedistributing initial load...")

    redistribute_load(
        grid,
        failed_line[0],
        failed_line[1],
        initial_load
    )

    # Step 3: Detect and remove overloaded lines
    round_number = 1

    while True:

        overloaded = []

        for u, v, data in grid.edges(data=True):

            utilization = (
                data["flow"] / data["capacity"]
            ) * 100

            if utilization > 100:
                overloaded.append(
                    (u, v, data["flow"])
                )

        if not overloaded:
            break

        print("\nCASCADE ROUND:", round_number)

        # Remove all overloaded lines in this round
        for u, v, flow in overloaded:

            print("\nOverloaded line failed:", u, "->", v)

            grid.remove_edge(u, v)

            failed_edges.append((u, v))

        # Redistribute the interrupted loads
        for u, v, flow in overloaded:

            print("\nTrying to redistribute:", flow)

            success = redistribute_load(
                grid, u, v, flow
            )

            if not success:
                unserved_load += flow

        round_number += 1

    # Step 4: Final grid condition
    print("\n========== FINAL GRID STATUS ==========")

    connected = nx.node_connected_component(
        grid, "Power Station"
    )

    disconnected = set(grid.nodes()) - connected

    print("\nFailed transmission lines:")
    for line in failed_edges:
        print(line)

    print("\nConnected nodes:")
    print(connected)

    print("\nDisconnected nodes:")
    print(disconnected)

    print("\nTotal failed lines:", len(failed_edges))

    print("Unserved load:", unserved_load)

    print("\nRemaining transmission lines:")

    for u, v, data in grid.edges(data=True):

        utilization = (
            data["flow"] / data["capacity"]
        ) * 100

        print(
            u, "->", v,
            "| Utilization:", round(utilization, 2), "%"
        )

    print("\nCascading failure simulation completed!")


if __name__ == "__main__":

    power_grid = create_power_grid()

    simulate_cascading_failure(
        power_grid,
        ("Power Station", "Substation A")
    )

