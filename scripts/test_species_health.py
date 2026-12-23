
from ecowatch.tools import get_species_health_distribution

results = get_species_health_distribution()

print("\n===== SPECIES HEALTH DISTRIBUTION =====")

for item in results:
    print(
        item["common_name"],
        "|",
        item["scientific_name"],
        "|",
        item["health_status"],
        "|",
        item["observation_count"],
    )
