from pathlib import Path

from ecowatch.database import initialise_database
from ecowatch.importer import import_csv


def main():
    csv_path = Path("data/raw/synthetic_demo_observations.csv")

    initialise_database()
    result = import_csv(csv_path)

    print("\n===== SYNTHETIC DEMO DATA IMPORT =====")
    print(f"Successfully imported: {result['imported']}")
    print(f"Rejected rows: {len(result['rejected'])}")

    for item in result["rejected"]:
        print(f"\nRow {item['row']} | Tree: {item['tree_id']}")
        for error in item["errors"]:
            print(f"  - {error}")


if __name__ == "__main__":
    main()
