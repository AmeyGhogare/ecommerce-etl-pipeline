
import logging

from sqlalchemy import text

from database.connection import get_engine


logger = logging.getLogger(__name__)


class DataQualityValidator:

    def __init__(self):

        self.engine = get_engine()

    # ==========================================
    # 1. GET TABLE RECORD COUNTS
    # ==========================================

    def get_table_counts(self, connection):

        tables = [
            "customers",
            "products",
            "orders",
            "order_items"
        ]

        counts = {}

        for table in tables:

            query = text(
                f"SELECT COUNT(*) FROM {table}"
            )

            count = connection.execute(query).scalar()

            counts[table] = count

        return counts

    # ==========================================
    # 2. DEFINE DATA QUALITY CHECKS
    # ==========================================

    def get_quality_checks(self):

        checks = {

            "Missing customer IDs": """
                SELECT COUNT(*)
                FROM customers
                WHERE customer_id IS NULL
            """,

            "Missing product IDs": """
                SELECT COUNT(*)
                FROM products
                WHERE product_id IS NULL
            """,

            "Missing order IDs": """
                SELECT COUNT(*)
                FROM orders
                WHERE order_id IS NULL
                   OR customer_id IS NULL
            """,

            "Missing order item IDs": """
                SELECT COUNT(*)
                FROM order_items
                WHERE order_id IS NULL
                   OR product_id IS NULL
            """,

            "Duplicate customer IDs": """
                SELECT COUNT(*)
                FROM (
                    SELECT customer_id
                    FROM customers
                    GROUP BY customer_id
                    HAVING COUNT(*) > 1
                ) AS duplicates
            """,

            "Duplicate product IDs": """
                SELECT COUNT(*)
                FROM (
                    SELECT product_id
                    FROM products
                    GROUP BY product_id
                    HAVING COUNT(*) > 1
                ) AS duplicates
            """,

            "Orphan orders": """
                SELECT COUNT(*)
                FROM orders o
                LEFT JOIN customers c
                    ON o.customer_id = c.customer_id
                WHERE c.customer_id IS NULL
            """,

            "Orphan order items": """
                SELECT COUNT(*)
                FROM order_items oi
                LEFT JOIN orders o
                    ON oi.order_id = o.order_id
                LEFT JOIN products p
                    ON oi.product_id = p.product_id
                WHERE o.order_id IS NULL
                   OR p.product_id IS NULL
            """,

            "Invalid product prices": """
                SELECT COUNT(*)
                FROM products
                WHERE price < 0
                   OR discount_percentage < 0
                   OR stock < 0
            """,

            "Invalid order item values": """
                SELECT COUNT(*)
                FROM order_items
                WHERE quantity <= 0
                   OR price < 0
                   OR total_amount < 0
                   OR discounted_total < 0
            """,

            "Order product count mismatch": """
                SELECT COUNT(*)
                FROM orders o
                LEFT JOIN (
                    SELECT order_id, COUNT(*) AS item_count
                    FROM order_items
                    GROUP BY order_id
                ) oi ON o.order_id = oi.order_id
                WHERE o.total_products <> COALESCE(oi.item_count, 0)
            """,

            "Order quantity mismatch": """
                SELECT COUNT(*)
                FROM orders o
                LEFT JOIN (
                    SELECT order_id, SUM(quantity) AS item_quantity
                    FROM order_items
                    GROUP BY order_id
                ) oi ON o.order_id = oi.order_id
                WHERE o.total_quantity <> COALESCE(oi.item_quantity, 0)
            """,

            "Order total mismatch": """
                SELECT COUNT(*)
                FROM orders o
                LEFT JOIN (
                    SELECT order_id, SUM(total_amount) AS item_total
                    FROM order_items
                    GROUP BY order_id
                ) oi ON o.order_id = oi.order_id
                WHERE ABS(
                    o.total_amount - COALESCE(oi.item_total, 0)
                ) > 0.01
            """,

            "Discounted total mismatch": """
                SELECT COUNT(*)
                FROM orders o
                LEFT JOIN (
                    SELECT order_id,
                           SUM(discounted_total) AS item_discounted_total
                    FROM order_items
                    GROUP BY order_id
                ) oi ON o.order_id = oi.order_id
                WHERE ABS(
                    o.discounted_total -
                    COALESCE(oi.item_discounted_total, 0)
                ) > 0.01
            """
        }

        return checks

    # ==========================================
    # 3. EXECUTE QUALITY CHECKS
    # ==========================================

    def run_quality_checks(self, connection):

        checks = self.get_quality_checks()

        results = []

        for check_name, query in checks.items():

            issue_count = connection.execute(
                text(query)
            ).scalar()

            status = "PASS" if issue_count == 0 else "FAIL"

            results.append({
                "check": check_name,
                "issues": issue_count,
                "status": status
            })

        return results

    # ==========================================
    # 4. GENERATE QUALITY REPORT
    # ==========================================

    def generate_report(self):

        logger.info("Starting data quality validation")

        with self.engine.connect() as connection:

            table_counts = self.get_table_counts(connection)

            quality_results = self.run_quality_checks(
                connection
            )

        passed = sum(
            1 for result in quality_results
            if result["status"] == "PASS"
        )

        failed = sum(
            1 for result in quality_results
            if result["status"] == "FAIL"
        )

        report = {
            "table_counts": table_counts,
            "checks": quality_results,
            "passed": passed,
            "failed": failed,
            "overall_status": "PASS" if failed == 0 else "FAIL"
        }

        return report

    # ==========================================
    # 5. DISPLAY REPORT
    # ==========================================

    def display_report(self):

        report = self.generate_report()

        print("\n" + "=" * 60)
        print("       E-COMMERCE DATA QUALITY REPORT")
        print("=" * 60)

        print("\nTABLE RECORD COUNTS")

        for table, count in report["table_counts"].items():

            print(f"{table:<20}: {count}")

        print("\nDATA QUALITY CHECKS")

        for result in report["checks"]:

            print(
                f"{result['status']:<6} | "
                f"{result['check']:<35} | "
                f"Issues: {result['issues']}"
            )

        print("\n" + "-" * 60)

        print("Passed Checks:", report["passed"])
        print("Failed Checks:", report["failed"])

        print(
            "Overall Status:",
            report["overall_status"]
        )

        print("=" * 60)

        return report
