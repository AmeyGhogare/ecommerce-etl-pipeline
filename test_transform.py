
import logging

from transformation.transform import DataTransformer


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


def main():

    transformer = DataTransformer()

    datasets = transformer.transform_all()

    print("\n========== TRANSFORMATION SUMMARY ==========")

    for name, df in datasets.items():

        print(f"\nDataset: {name}")

        print("Total Records:", len(df))

        print("Total Columns:", len(df.columns))

        print("\nFirst 5 Records:")

        print(df.head())

        print("\nMissing Values:")

        print(df.isnull().sum())

    print("\nTransformation Completed Successfully")


if __name__ == "__main__":

    main()
