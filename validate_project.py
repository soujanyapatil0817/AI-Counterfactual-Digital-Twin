
import grid_simulation as project

print("\n========================================")
print("       PROJECT VALIDATION TEST")
print("========================================")

# TEST 1: Normal grid
print("\nTEST 1: Normal Power Grid")

grid = project.create_power_grid()
normal_supply, _ = project.calculate_power_flow(grid)

assert normal_supply == 90

print("PASS: Normal supply is 90 MW")


# TEST 2: Single line failure
print("\nTEST 2: Single Line Failure")

single_grid = grid.copy()

single_grid.remove_edge(
    "Power Station",
    "Substation A"
)

single_supply, _ = project.calculate_power_flow(single_grid)

assert single_supply == 90

print("PASS: Single failure supply is 90 MW")


# TEST 3: Cascading failure
print("\nTEST 3: Cascading Failure")

cascade_grid, failed_lines = project.simulate_cascading_failure(
    grid.copy(),
    ("Power Station", "Substation A")
)

cascade_supply, _ = project.calculate_power_flow(cascade_grid)

assert len(failed_lines) == 2
assert cascade_supply == 0

print("PASS: Cascading failure detected")
print("PASS: Two transmission lines failed")
print("PASS: Electricity supply reduced to 0 MW")


# TEST 4: Intelligent restoration
print("\nTEST 4: Intelligent Restoration")

restored_grid, restored_lines, remaining_lines = (
    project.intelligent_restoration_optimization(
        cascade_grid.copy(),
        failed_lines
    )
)

restored_supply, _ = project.calculate_power_flow(restored_grid)

assert restored_supply == 90
assert len(restored_lines) >= 1

print("PASS: Intelligent restoration completed")
print("PASS: Electricity supply recovered to 90 MW")


# TEST 5: Final grid validation
print("\nTEST 5: Final Grid Validation")

assert restored_supply == 90
assert restored_supply <= 120

print("PASS: Final electricity supply is valid")


print("\n========================================")
print(" ALL VALIDATION TESTS PASSED!")
print(" PROJECT VALIDATION SUCCESSFUL")
print("========================================")
