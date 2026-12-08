
import logging
from pathlib import Path

import pandas as pd

from sqlalchemy import MetaData, Table
from sqlalchemy.dialects.mysql import insert

from database.connection import get_engine


logger = logging.getLogger(__name__)

BASE_DIR = Path(__file__).resolve().parent.parent
PROCESSED_DATA_DIR = BASE_DIR / "data" / "processed"


class DataLoader:

    def __init__(self):

        self.engine = get_engine()
        self.metadata = MetaData()

    # ==========================================
    # 1. READ PROCESSED CSV FILE
    # ==========================================

    def read_processed_data(self, filename):

        file_path = PROCESSED_DATA_DIR / f"{filename}.csv"

        if not file_path.exists():
            raise FileNotFoundError(
                f"Processed file not found: {file_path}"
            )

        df = pd.read_csv(file_path)

        logger.info(
            "Loaded processed file: %s | Records: %s",
            filename,
            len(df)
        )

        return df

    # ==========================================
    # 2. CONVERT DATAFRAME TO RECORDS
    # ==========================================

    def dataframe_to_records(self, df):

        df = df.astype(object).where(
            pd.notna(df),
            None
        )

        return df.to_dict(orient="records")

    # ==========================================
    # 3. UPSERT DATA INTO MYSQL
    # ==========================================

    def upsert_data(
        self,
        connection,
        table_name,
        records,
        batch_size=500
    ):

        if not records:
            logger.warning(
                "No records available for %s",
                table_name
            )
            return 0

        table = Table(
            table_name,
            self.metadata,
            autoload_with=connection
        )

        total_records = len(records)

        # Use only columns supplied by the incoming data.
        incoming_columns = list(records[0].keys())

        # Validate incoming columns against the database table.
        table_columns = {column.name for column in table.columns}

        invalid_columns = set(incoming_columns) - table_columns

        if invalid_columns:
            raise ValueError(
                f"Invalid columns for {table_name}: {invalid_columns}"
            )

        for start in range(0, total_records, batch_size):

            batch = records[start:start + batch_size]

            statement = insert(table).values(batch)

            # Update only incoming columns.
            # Do not update primary keys or auto-generated columns.
            update_values = {
                column: statement.inserted[column]
                for column in incoming_columns
                if column not in (
                    "created_at",
                    "updated_at",
                    "item_id"
                )
            }

            if update_values:
                statement = statement.on_duplicate_key_update(
                    **update_values
                )

            connection.execute(statement)

            logger.info(
                "%s: Processed batch %s - %s",
                table_name,
                start + 1,
                start + len(batch)
            )

        logger.info(
            "%s loading completed: %s records submitted",
            table_name,
            total_records
        )

        return total_records

    # ==========================================
    # 4. LOAD ALL DATASETS
    # ==========================================

    def load_all(self):

        logger.info("Starting MySQL data loading")

        # Read processed CSV datasets
        customers_df = self.read_processed_data("customers")
        products_df = self.read_processed_data("products")
        orders_df = self.read_processed_data("orders")
        order_items_df = self.read_processed_data("order_items")

        # Convert DataFrames into records
        customers = self.dataframe_to_records(customers_df)
        products = self.dataframe_to_records(products_df)
        orders = self.dataframe_to_records(orders_df)
        order_items = self.dataframe_to_records(order_items_df)

        # Maintain foreign-key dependency order.
        # All operations run in one transaction.
        with self.engine.begin() as connection:

            summary = {}

            summary["customers"] = self.upsert_data(
                connection,
                "customers",
                customers
            )

            summary["products"] = self.upsert_data(
                connection,
                "products",
                products
            )

            summary["orders"] = self.upsert_data(
                connection,
                "orders",
                orders
            )

            summary["order_items"] = self.upsert_data(
                connection,
                "order_items",
                order_items
            )

        logger.info("MySQL loading completed successfully")

        return summary
