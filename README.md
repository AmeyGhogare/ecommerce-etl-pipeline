# E-Commerce Data Ingestion & ETL Pipeline

An end-to-end **Data Engineering project** that extracts e-commerce data from a REST API, transforms and cleans it using Python and Pandas, and loads it into a MySQL data warehouse.

The project demonstrates core ETL concepts, API integration, data transformation, relational database management, data quality validation, logging, error handling, and Docker containerization.

## Project Overview

E-commerce applications generate data across multiple entities, including customers, products, and orders. Managing this data requires a structured pipeline to extract, transform, validate, and store it for further analysis.

This project automates that process by building an ETL pipeline using the DummyJSON REST API as its data source and MySQL as its destination.

## Key Features

- **API Data Extraction:** Extracts products, customers, and cart records from DummyJSON.
- **Pagination:** Retrieves records across multiple API pages.
- **Data Transformation:** Uses Pandas to clean, normalize, and transform raw JSON data.
- **Data Loading:** Loads transformed datasets into MySQL using SQLAlchemy.
- **UPSERT Operations:** Updates existing records or inserts new records.
- **Data Quality Validation:** Checks missing values, duplicates, invalid values, foreign-key relationships, and order-total consistency.
- **Error Handling:** Handles API and pipeline execution failures.
- **Retry Mechanism:** Uses Tenacity to retry temporary API connection failures.
- **Centralized Logging:** Maintains application and error logs with log rotation.
- **Docker Support:** Packages the ETL application for containerized execution.

## Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python 3.10 |
| Data Extraction | REST API, Requests |
| Data Transformation | Pandas |
| Database | MySQL |
| Database Connectivity | SQLAlchemy, PyMySQL |
| Configuration | Python-dotenv |
| Retry Mechanism | Tenacity |
| Logging | Python Logging |
| Containerization | Docker, Docker Compose |
| Version Control | Git, GitHub |

## ETL Architecture

```mermaid
flowchart TD
    A["DummyJSON REST API"] --> B["Data Extraction"]
    B --> C["Pagination and API Retry"]
    C --> D["Raw JSON Files"]
    D --> E["Data Transformation"]
    E --> F["Pandas Data Cleaning"]
    F --> G["Processed CSV Files"]
    G --> H["MySQL Data Warehouse"]
    H --> I["Data Quality Validation"]
    I --> J["Validation Report"]
    K["Logging and Error Handling"] -.-> B
    K -.-> E
    K -.-> H
    L["Docker Container"] -.-> B
```

## Data Source

**API:** [DummyJSON](https://dummyjson.com/)

The pipeline extracts data from these endpoints:

| Dataset | API Endpoint | Description |
|---|---|---|
| Products | `/products` | Product information |
| Customers | `/users` | Customer information |
| Orders | `/carts` | Cart records used as order-like records |

**Note:** DummyJSON provides cart data rather than genuine transactional order records. The pipeline maps carts into an order and order-item structure. Actual order dates are not provided by the source and are therefore left NULL.

## Database Design

The MySQL database is named `ecommerce_dw`.

It contains four relational tables:

### 1. Customers

Stores customer information.

- customer_id (Primary Key)
- first_name
- last_name
- email
- phone
- username
- age
- gender
- city
- state
- country

### 2. Products

Stores product details.

- product_id (Primary Key)
- title
- description
- category
- brand
- price
- discount_percentage
- rating
- stock
- sku
- availability_status

### 3. Orders

Stores order-like records derived from API carts.

- order_id (Primary Key)
- customer_id (Foreign Key)
- total_amount
- discounted_total
- total_products
- total_quantity
- order_date

### 4. Order Items

Stores individual products associated with each order.

- item_id (Primary Key)
- order_id (Foreign Key)
- product_id (Foreign Key)
- product_title
- quantity
- price
- total_amount
- discounted_total

## Project Structure

```text
ecommerce-etl-pipeline/
│
├── config/
│   ├── __init__.py
│   └── settings.py
│
├── extraction/
│   ├── __init__.py
│   ├── api_client.py
│   └── extract.py
│
├── transformation/
│   ├── __init__.py
│   └── transform.py
│
├── database/
│   ├── __init__.py
│   ├── connection.py
│   ├── loader.py
│   └── schema.sql
│
├── validation/
│   ├── __init__.py
│   └── data_quality.py
│
├── logging_config/
│   ├── __init__.py
│   └── logger.py
│
├── data/
│   ├── raw/
│   └── processed/
│
├── logs/
│
├── Dockerfile
├── docker-compose.yml
├── .dockerignore
├── .env.example
├── .gitignore
├── requirements.txt
├── main.py
├── test_api.py
├── test_load.py
├── test_transform.py
├── test_validation.py
├── test_logging.py
└── README.md
```

## ETL Workflow

### Step 1: Data Extraction

- Connects to DummyJSON REST API using Requests.
- Extracts products, customers, and cart records.
- Implements pagination using `limit` and `skip`.
- Handles temporary connection failures using Tenacity.
- Saves extracted datasets as timestamped JSON files.

### Step 2: Data Transformation

Uses Pandas to:

- Flatten nested customer address information.
- Rename API fields into consistent database column names.
- Remove duplicate records.
- Handle missing values.
- Convert numeric columns into appropriate data types.
- Normalize customer email addresses.
- Split cart records into orders and order items.
- Save transformed datasets as CSV files.

### Step 3: Data Loading

- Establishes a MySQL connection using SQLAlchemy.
- Loads processed CSV files.
- Converts DataFrames into database records.
- Uses batch processing for database operations.
- Uses MySQL UPSERT operations to handle existing customer, product, and order records.
- Loads parent records before dependent records to respect foreign-key relationships.

### Step 4: Data Quality Validation

The validation module checks:

- Missing customer, product, and order IDs.
- Duplicate primary-key values.
- Orphan orders.
- Orphan order items.
- Invalid product prices and stock values.
- Invalid order-item quantities and amounts.
- Order product-count consistency.
- Order quantity consistency.
- Order total reconciliation.
- Discounted total reconciliation.

Each validation check produces a PASS or FAIL result.

### Step 5: Logging and Error Handling

- Centralized logging configuration.
- Console and file-based logging.
- Separate application and error log files.
- Rotating log files with configurable size limits.
- Exception logging for pipeline failures.
- API retry handling for temporary connection errors.

## Installation and Setup

### Prerequisites

Install the following:

- Python 3.10
- MySQL Server
- MySQL Workbench (recommended)
- Docker Desktop
- Git
- Visual Studio Code (recommended)

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/ecommerce-etl-pipeline.git

cd ecommerce-etl-pipeline
```

### 2. Create a Virtual Environment

Windows PowerShell:

```powershell
python -m venv venv

venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```powershell
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root using `.env.example` as a template.

```env
API_BASE_URL=https://dummyjson.com

DB_HOST=localhost
DB_PORT=3306
DB_NAME=ecommerce_dw
DB_USER=root
DB_PASSWORD=your_mysql_password
```

Replace the database password with your actual MySQL password.

### 5. Create the MySQL Database

Open MySQL Workbench and execute:

```sql
CREATE DATABASE IF NOT EXISTS ecommerce_dw;
```

Then execute the SQL statements in:

```text
database/schema.sql
```

This creates the required tables and indexes.

## Running the Pipeline

Run the complete ETL pipeline:

```powershell
python main.py
```

The application performs:

1. Data extraction from the API.
2. Data transformation using Pandas.
3. Loading into MySQL.
4. Logging of execution details.

## Running Data Quality Validation

Execute:

```powershell
python test_validation.py
```

The validation module generates a report containing table record counts and individual data-quality check results.

## Running with Docker

### 1. Build the Docker Image

```powershell
docker compose build
```

### 2. Run the Pipeline

```powershell
docker compose up
```

The Docker container uses `host.docker.internal` to connect to a MySQL server running on the Windows host.

### 3. View Container Logs

```powershell
docker logs ecommerce-etl-pipeline
```

### 4. Check Container Status

```powershell
docker ps -a
```

A container exit code of `0` indicates successful completion of the ETL process.

## Sample Dataset

During development, the DummyJSON API returned the following records:

| Dataset | Records Extracted |
|---|---:|
| Products | 194 |
| Customers | 208 |
| Cart Records / Orders | 208 |
| Order Items | 788 |

These are development-run counts, not guaranteed counts for every future execution.

## Future Enhancements

- Implement incremental data loading using timestamps or source-side change tracking where available.
- Add Apache Airflow for scheduled ETL orchestration.
- Introduce automated unit and integration tests using Pytest.
- Add CI/CD using GitHub Actions.
- Implement a reporting dashboard using Power BI.
- Add a dedicated staging layer and stronger reconciliation reporting.
- Improve order-item UPSERT behavior with a unique constraint on `(order_id, product_id)` to make repeated loads safe.

## Learning Outcomes

Through this project, I gained practical experience with:

- Building an end-to-end ETL pipeline.
- Extracting data from REST APIs.
- Handling paginated API responses.
- Transforming semi-structured JSON data.
- Designing relational database schemas.
- Loading data into MySQL using SQLAlchemy.
- Implementing SQL-based data quality checks.
- Building logging and retry mechanisms.
- Containerizing Python applications using Docker.

## Author

**Amey Ghogare**

---

If you found this project useful, feel free to explore the repository and share your feedback.
