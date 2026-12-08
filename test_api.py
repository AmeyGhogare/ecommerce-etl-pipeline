
import requests

url = "https://dummyjson.com/products"

params = {
    "limit": 10,
    "skip": 0
}

try:

    response = requests.get(
        url,
        params=params,
        timeout=15
    )

    response.raise_for_status()

    data = response.json()

    print("API Connected Successfully")

    print("Total Products:", data["total"])

    print("Products Received:", len(data["products"]))

except requests.exceptions.Timeout:
    print("Error: API request timed out.")

except requests.exceptions.ConnectionError:
    print("Error: Unable to connect to API.")
    print("Check your internet and DNS connection.")

except requests.exceptions.HTTPError as e:
    print("HTTP Error:", e)

except requests.exceptions.RequestException as e:
    print("Request Error:", e)
