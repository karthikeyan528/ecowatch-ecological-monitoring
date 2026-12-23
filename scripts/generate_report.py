
from ecowatch.reports import get_tree_summary


def main():
    report = get_tree_summary()

    print("\n========== ECOWATCH ECOLOGICAL REPORT ==========")

    print(f"\nTotal recorded trees: {report['total_trees']}")
    print(f"Distinct species: {report['species_count']}")
    print(f"Average tree height: {report['average_height']} m")
    print(f"Average canopy diameter: {report['average_canopy']} m")

    print("\n--- Tree Health Distribution ---")

    for status, count in report["health_distribution"].items():
        print(f"{status.capitalize()}: {count}")

    print("\n================================================")


if __name__ == "__main__":
    main()

