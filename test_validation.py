
import logging

from validation.data_quality import DataQualityValidator


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


def main():

    validator = DataQualityValidator()

    report = validator.display_report()

    if report["overall_status"] == "PASS":

        print("\nAll data quality checks passed!")

    else:

        print("\nSome data quality checks failed.")
        print("Review the report above.")


if __name__ == "__main__":

    main()
