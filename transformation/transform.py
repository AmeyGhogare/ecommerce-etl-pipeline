
import json
import logging

import pandas as pd

from pathlib import Path

from config.settings import RAW_DATA_DIR, BASE_DIR


# Configure logger
logger = logging.getLogger(__name__)


# Processed data directory
PROCESSED_DATA_DIR = BASE_DIR / "data" / "processed"

PROCESSED_DATA_DIR.mkdir(
    parents=True,
    exist_ok=True
)


class DataTransformer:

    def __init__(self):

        self.customers_df = None
        self.products_df = None
        self.orders_df = None
        self.order_items_df = None

    # ==========================================
    # 1. LOAD RAW JSON DATA
    # ==========================================

    def load_raw_data(self, dataset_name):

        files = list(
            RAW_DATA_DIR.glob(f"{dataset_name}_*.json")
        )

        if not files:

            raise FileNotFoundError(
                f"No raw files found for {dataset_name}"
            )

        # Select latest extracted file
        latest_file = max(
            files,
            key=lambda file: file.stat().st_mtime
        )

        logger.info(
            "Loading raw file: %s",
            latest_file.name
        )

        with open(
            latest_file,
            "r",
            encoding="utf-8"
        ) as file:

            data = json.load(file)

        return data

    # ==========================================
    # 2. TRANSFORM CUSTOMER DATA
    # ==========================================

    def transform_customers(self, raw_customers):

        df = pd.DataFrame(raw_customers)

        # Extract nested address information
        df["city"] = df["address"].apply(
            lambda x: x.get("city") if isinstance(x, dict) else None
        )

        df["state"] = df["address"].apply(
            lambda x: x.get("state") if isinstance(x, dict) else None
        )

        df["country"] = df["address"].apply(
            lambda x: x.get("country") if isinstance(x, dict) else None
        )

        # Rename columns
        df = df.rename(columns={
            "id": "customer_id",
            "firstName": "first_name",
            "lastName": "last_name"
        })

        # Select required columns
        df = df[[
            "customer_id",
            "first_name",
            "last_name",
            "email",
            "phone",
            "username",
            "age",
            "gender",
            "city",
            "state",
            "country"
        ]]

        # Remove duplicate customers
        df = df.drop_duplicates(
            subset=["customer_id"],
            keep="last"
        )

        # Standardize text columns
        text_columns = [
            "first_name",
            "last_name",
            "email",
            "phone",
            "username",
            "gender",
            "city",
            "state",
            "country"
        ]

        for column in text_columns:

            df[column] = df[column].apply(
                lambda value: (
                    value.strip()
                    if isinstance(value, str)
                    else value
                )
            )

        # Clean email values
        df["email"] = df["email"].str.lower()

        # Convert data types
        df["customer_id"] = pd.to_numeric(
            df["customer_id"],
            errors="coerce"
        )

        df["age"] = pd.to_numeric(
            df["age"],
            errors="coerce"
        )

        # Remove records without primary key
        df = df.dropna(
            subset=["customer_id"]
        )

        df["customer_id"] = df["customer_id"].astype(int)

        logger.info(
            "Customer transformation completed: %s records",
            len(df)
        )

        return df

    # ==========================================
    # 3. TRANSFORM PRODUCT DATA
    # ==========================================

    def transform_products(self, raw_products):

        df = pd.DataFrame(raw_products)

        # Rename columns
        df = df.rename(columns={
            "id": "product_id",
            "discountPercentage": "discount_percentage",
            "availabilityStatus": "availability_status"
        })

        # Select required columns
        df = df[[
            "product_id",
            "title",
            "description",
            "category",
            "brand",
            "price",
            "discount_percentage",
            "rating",
            "stock",
            "sku",
            "availability_status"
        ]]

        # Remove duplicate products
        df = df.drop_duplicates(
            subset=["product_id"],
            keep="last"
        )

        # Clean text fields
        text_columns = [
            "title",
            "description",
            "category",
            "brand",
            "sku",
            "availability_status"
        ]

        for column in text_columns:

            df[column] = df[column].apply(
                lambda value: (
                    value.strip()
                    if isinstance(value, str)
                    else value
                )
            )

        # Convert numeric columns
        numeric_columns = [
            "product_id",
            "price",
            "discount_percentage",
            "rating",
            "stock"
        ]

        for column in numeric_columns:

            df[column] = pd.to_numeric(
                df[column],
                errors="coerce"
            )

        # Remove products without primary key
        df = df.dropna(
            subset=["product_id"]
        )

        df["product_id"] = df["product_id"].astype(int)

        logger.info(
            "Product transformation completed: %s records",
            len(df)
        )

        return df

    # ==========================================
    # 4. TRANSFORM ORDER DATA
    # ==========================================

    def transform_orders(self, raw_orders):

        df = pd.DataFrame(raw_orders)

        # Rename columns
        df = df.rename(columns={
            "id": "order_id",
            "userId": "customer_id",
            "total": "total_amount",
            "discountedTotal": "discounted_total",
            "totalProducts": "total_products",
            "totalQuantity": "total_quantity"
        })

        # Select required columns
        df = df[[
            "order_id",
            "customer_id",
            "total_amount",
            "discounted_total",
            "total_products",
            "total_quantity"
        ]]

        # Remove duplicate orders
        df = df.drop_duplicates(
            subset=["order_id"],
            keep="last"
        )

        # Convert numeric columns
        numeric_columns = [
            "order_id",
            "customer_id",
            "total_amount",
            "discounted_total",
            "total_products",
            "total_quantity"
        ]

        for column in numeric_columns:

            df[column] = pd.to_numeric(
                df[column],
                errors="coerce"
            )

        # Remove orders without primary or foreign key
        df = df.dropna(
            subset=["order_id", "customer_id"]
        )

        df["order_id"] = df["order_id"].astype(int)

        df["customer_id"] = df["customer_id"].astype(int)

        # Source does not provide a real order date
        df["order_date"] = pd.NaT

        logger.info(
            "Order transformation completed: %s records",
            len(df)
        )

        return df

    # ==========================================
    # 5. EXTRACT ORDER ITEMS
    # ==========================================

    def transform_order_items(self, raw_orders):

        order_items = []

        for order in raw_orders:

            order_id = order.get("id")

            products = order.get("products", [])

            for product in products:

                order_items.append({

                    "order_id": order_id,

                    "product_id": product.get("id"),

                    "product_title": product.get("title"),

                    "quantity": product.get("quantity"),

                    "price": product.get("price"),

                    "total_amount": product.get("total"),

                    "discounted_total": product.get(
                        "discountedTotal"
                    )

                })

        df = pd.DataFrame(order_items)

        if df.empty:

            return pd.DataFrame(columns=[
                "order_id",
                "product_id",
                "product_title",
                "quantity",
                "price",
                "total_amount",
                "discounted_total"
            ])

        # Remove duplicate order-product combinations
        df = df.drop_duplicates(
            subset=["order_id", "product_id"],
            keep="last"
        )

        # Convert numeric fields
        numeric_columns = [
            "order_id",
            "product_id",
            "quantity",
            "price",
            "total_amount",
            "discounted_total"
        ]

        for column in numeric_columns:

            df[column] = pd.to_numeric(
                df[column],
                errors="coerce"
            )

        # Remove invalid identifiers
        df = df.dropna(
            subset=["order_id", "product_id"]
        )

        df["order_id"] = df["order_id"].astype(int)

        df["product_id"] = df["product_id"].astype(int)

        logger.info(
            "Order items transformation completed: %s records",
            len(df)
        )

        return df

    # ==========================================
    # 6. SAVE PROCESSED DATA
    # ==========================================

    def save_processed_data(self, df, filename):

        file_path = (
            PROCESSED_DATA_DIR / f"{filename}.csv"
        )

        df.to_csv(
            file_path,
            index=False
        )

        logger.info(
            "Processed data saved: %s",
            file_path
        )

        return file_path

    # ==========================================
    # 7. EXECUTE COMPLETE TRANSFORMATION
    # ==========================================

    def transform_all(self):

        logger.info("Starting data transformation")

        raw_customers = self.load_raw_data("customers")

        raw_products = self.load_raw_data("products")

        raw_orders = self.load_raw_data("orders")

        self.customers_df = self.transform_customers(
            raw_customers
        )

        self.products_df = self.transform_products(
            raw_products
        )

        self.orders_df = self.transform_orders(
            raw_orders
        )

        self.order_items_df = self.transform_order_items(
            raw_orders
        )

        # Save processed datasets
        self.save_processed_data(
            self.customers_df,
            "customers"
        )

        self.save_processed_data(
            self.products_df,
            "products"
        )

        self.save_processed_data(
            self.orders_df,
            "orders"
        )

        self.save_processed_data(
            self.order_items_df,
            "order_items"
        )

        logger.info("Data transformation completed")

        return {
            "customers": self.customers_df,
            "products": self.products_df,
            "orders": self.orders_df,
            "order_items": self.order_items_df
        }
