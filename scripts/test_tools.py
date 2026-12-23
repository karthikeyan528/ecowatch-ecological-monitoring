
from ecowatch.tools import (
    get_total_trees,
    get_health_distribution,
    get_poor_health_trees
)

print("===== ECOWATCH DATA TOOLS =====")

print("\nTotal trees:", get_total_trees())

print("\nHealth distribution:")
print(get_health_distribution())

print("\nTrees in poor health:")
print(get_poor_health_trees())
