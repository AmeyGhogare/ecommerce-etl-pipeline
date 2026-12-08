
import logging

from database.loader import DataLoader


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


def main():

    loader = DataLoader()

    try:

        results = loader.load_all()

        print("\n========== MYSQL LOADING SUMMARY ==========")

        total_records = 0

        for table, count in results.items():

            print(f"\nTable: {table}")

            print(f"Records Submitted: {count}")

            total_records += count

        print("\nTotal Records Submitted:", total_records)

        print("\nMySQL Loading Completed Successfully")

    except Exception:

        logging.exception(
            "Database loading failed"
        )

        raise


if __name__ == "__main__":

    main()
