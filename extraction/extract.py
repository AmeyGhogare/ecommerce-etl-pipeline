
import json
import logging

from datetime import datetime, timezone

from extraction.api_client import APIClient

from config.settings import (
    PAGE_SIZE,
    RAW_DATA_DIR
)


logger = logging.getLogger(__name__)


class DataExtractor:

    def __init__(self):

        self.api_client = APIClient()

    def extract_paginated_data(self, endpoint):

        all_records = []

        skip = 0

        while True:

            params = {
                "limit": PAGE_SIZE,
                "skip": skip
            }

            logger.info(
                "Extracting %s | skip=%s",
                endpoint,
                skip
            )

            response = self.api_client.get(
                endpoint,
                params=params
            )

            records = response.get(endpoint, [])

            total_records = response.get("total", 0)

            if not records:
                break

            all_records.extend(records)

            logger.info(
                "Fetched %s records from %s",
                len(records),
                endpoint
            )

            skip += len(records)

            if skip >= total_records:
                break

        logger.info(
            "Total extracted from %s: %s",
            endpoint,
            len(all_records)
        )

        return all_records

    def save_raw_data(self, data, filename):

        timestamp = datetime.now(
            timezone.utc
        ).strftime("%Y%m%d_%H%M%S")

        file_path = RAW_DATA_DIR / (
            f"{filename}_{timestamp}.json"
        )

        with open(
            file_path,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                data,
                file,
                indent=4,
                ensure_ascii=False
            )

        logger.info(
            "Raw data saved: %s",
            file_path
        )

        return file_path

    def extract_all(self):

        datasets = {
            "products": "products",
            "customers": "users",
            "orders": "carts"
        }

        results = {}

        try:

            for dataset_name, endpoint in datasets.items():

                logger.info(
                    "Starting extraction: %s",
                    dataset_name
                )

                records = self.extract_paginated_data(
                    endpoint
                )

                file_path = self.save_raw_data(
                    records,
                    dataset_name
                )

                results[dataset_name] = {
                    "record_count": len(records),
                    "file_path": str(file_path)
                }

            return results

        finally:

            self.api_client.close()
