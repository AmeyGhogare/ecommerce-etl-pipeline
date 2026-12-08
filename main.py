
import logging
import time
import traceback

from logging_config.logger import setup_logger

from extraction.extract import DataExtractor
from transformation.transform import DataTransformer
from database.loader import DataLoader


logger = setup_logger()


def run_pipeline():

    start_time = time.time()

    logger.info("=" * 60)
    logger.info("E-COMMERCE ETL PIPELINE STARTED")
    logger.info("=" * 60)

    summary = {}

    try:

        # ======================================
        # 1. EXTRACTION
        # ======================================

        logger.info("PHASE 1: DATA EXTRACTION STARTED")

        extractor = DataExtractor()

        extraction_results = extractor.extract_all()

        summary["extraction"] = extraction_results

        logger.info("DATA EXTRACTION COMPLETED")

        # ======================================
        # 2. TRANSFORMATION
        # ======================================

        logger.info("PHASE 2: DATA TRANSFORMATION STARTED")

        transformer = DataTransformer()

        transformation_results = transformer.transform_all()

        summary["transformation"] = {
            name: len(df)
            for name, df in transformation_results.items()
        }

        logger.info("DATA TRANSFORMATION COMPLETED")

        # ======================================
        # 3. MYSQL LOADING
        # ======================================

        logger.info("PHASE 3: MYSQL LOADING STARTED")

        loader = DataLoader()

        loading_results = loader.load_all()

        summary["loading"] = loading_results

        logger.info("MYSQL LOADING COMPLETED")

        # ======================================
        # PIPELINE SUCCESS
        # ======================================

        elapsed_time = round(time.time() - start_time, 2)

        logger.info("=" * 60)
        logger.info("ETL PIPELINE COMPLETED SUCCESSFULLY")
        logger.info("Execution Time: %s seconds", elapsed_time)
        logger.info("Pipeline Summary: %s", summary)
        logger.info("=" * 60)

        return summary

    except Exception:

        logger.exception("ETL PIPELINE FAILED")

        raise


if __name__ == "__main__":

    try:

        run_pipeline()

    except Exception:

        print("\nPipeline execution failed.")
        print("Check logs/errors.log for details.")
