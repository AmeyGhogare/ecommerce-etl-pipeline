
import logging

from logging_config.logger import setup_logger


logger = setup_logger()

logger.info("This is an information message.")

logger.warning("This is a warning message.")

logger.error("This is a test error message.")

print("\nLogging test completed.")
