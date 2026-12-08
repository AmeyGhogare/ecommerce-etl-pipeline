
import requests
import logging

from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception_type
)

from config.settings import (
    API_BASE_URL,
    REQUEST_TIMEOUT
)

# Configure logger
logger = logging.getLogger(__name__)


class APIClient:

    def __init__(self):

        self.base_url = API_BASE_URL

        self.session = requests.Session()

        self.session.headers.update({
            "Accept": "application/json",
            "User-Agent": "Ecommerce-ETL-Pipeline/1.0"
        })

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(
            multiplier=1,
            min=2,
            max=10
        ),
        retry=retry_if_exception_type(
            (
                requests.exceptions.ConnectionError,
                requests.exceptions.Timeout
            )
        ),
        reraise=True
    )
    def get(self, endpoint, params=None):

        url = f"{self.base_url}/{endpoint.lstrip('/')}"

        try:

            logger.info("Sending API request: %s", url)

            response = self.session.get(
                url,
                params=params,
                timeout=REQUEST_TIMEOUT
            )

            response.raise_for_status()

            logger.info(
                "API request successful: %s",
                response.status_code
            )

            return response.json()

        except requests.exceptions.RequestException:

            logger.exception(
                "API request failed: %s",
                url
            )

            raise

    def close(self):

        self.session.close()
