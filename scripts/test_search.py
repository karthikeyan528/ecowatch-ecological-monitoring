
from ecowatch.tools import get_tree_by_id, get_tallest_trees

print("===== TREE SEARCH =====")

print("\nSearch T001:")
print(get_tree_by_id("T001"))

print("\nTop tallest trees:")
print(get_tallest_trees(5))
