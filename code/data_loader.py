from pathlib import Path
import sqlite3
import csv


# ==========================================
# PROJECT PATH CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent
DATASET_DIR = BASE_DIR / "dataset"


# ==========================================
# CAMPAIGN DATA LOADER
# ==========================================

class CampaignDataLoader:

    def __init__(self):
        self.dataset_dir = DATASET_DIR

    # --------------------------------------
    # READ SQLITE DATABASE
    # --------------------------------------

    def query_database(self, database, query, params=()):
        """
        Execute read-only SQLite queries.
        """

        db_path = self.dataset_dir / database

        if not db_path.exists():
            raise FileNotFoundError(
                f"Database not found: {db_path}"
            )

        db_uri = f"{db_path.as_uri()}?mode=ro"

        with sqlite3.connect(
            db_uri,
            uri=True
        ) as conn:

            conn.row_factory = sqlite3.Row

            cursor = conn.execute(query, params)

            return [
                dict(row)
                for row in cursor.fetchall()
            ]

    # --------------------------------------
    # LOAD MARKETING REQUESTS
    # --------------------------------------

    def load_requests(self, sample=False):
        """
        Load sample or scored marketing requests.
        """

        filename = (
            "sample_marketing_requests.csv"
            if sample
            else "marketing_requests.csv"
        )

        file_path = self.dataset_dir / filename

        if not file_path.exists():
            raise FileNotFoundError(
                f"Request file not found: {file_path}"
            )

        with open(
            file_path,
            "r",
            encoding="utf-8-sig",
            newline=""
        ) as file:

            return list(csv.DictReader(file))

    # --------------------------------------
    # GET ELIGIBLE CASE SCOPES
    # --------------------------------------

    def get_case_scopes(self, case_id):
        """
        Retrieve eligible scopes for a case.
        """

        return self.query_database(
            "case_scopes.sqlite",
            """
            SELECT *
            FROM case_scopes
            WHERE case_id = ?
              AND eligible = 1
            """,
            (case_id,)
        )

    # --------------------------------------
    # GET DELIVERY RECORDS
    # --------------------------------------

    def get_deliveries(self, scope_id):
        """
        Retrieve delivery records for a scope.
        """

        return self.query_database(
            "delivery_report.sqlite",
            """
            SELECT *
            FROM delivery_report
            WHERE scope_id = ?
            ORDER BY delivery_date
            """,
            (scope_id,)
        )

    # --------------------------------------
    # GET AD DETAILS
    # --------------------------------------

    def get_ad(self, ad_id):
        """
        Retrieve advertisement creative details.
        """

        return self.query_database(
            "ads.sqlite",
            """
            SELECT *
            FROM ads
            WHERE ad_id = ?
            """,
            (ad_id,)
        )

    # --------------------------------------
    # GET OUTCOME REPORTS
    # --------------------------------------

    def get_outcomes(self, delivery_id, as_of):
        """
        Retrieve outcome reports available
        on or before the cutoff date.
        """

        return self.query_database(
            "outcome_reports.sqlite",
            """
            SELECT *
            FROM outcome_reports
            WHERE delivery_id = ?
              AND reported_on <= ?
            ORDER BY reported_on DESC
            """,
            (delivery_id, as_of)
        )

    # --------------------------------------
    # GET SECONDARY METRIC REPORTS
    # --------------------------------------

    def get_secondary_metrics(self, delivery_id, as_of):
        """
        Retrieve secondary reports available
        on or before the cutoff date.
        """

        return self.query_database(
            "secondary_reports.sqlite",
            """
            SELECT *
            FROM secondary_reports
            WHERE delivery_id = ?
              AND reported_on <= ?
            ORDER BY reported_on DESC
            """,
            (delivery_id, as_of)
        )

    # --------------------------------------
    # GET AD SPENDING LIMITS
    # --------------------------------------

    def get_ad_limits(self, scope_id, as_of):
        """
        Retrieve ad-specific limits available
        by the decision cutoff.
        """

        return self.query_database(
            "ad_limits.sqlite",
            """
            SELECT *
            FROM ad_limits
            WHERE scope_id = ?
              AND reported_on <= ?
              AND effective_on <= ?
            ORDER BY reported_on DESC
            """,
            (scope_id, as_of, as_of)
        )

    # --------------------------------------
    # GET COMPLETED A/B TEST RECORDS
    # --------------------------------------

    def get_ab_tests(self, delivery_id, as_of):
        """
        Retrieve comparison records available
        by the decision cutoff.
        """

        return self.query_database(
            "ab_tests.sqlite",
            """
            SELECT *
            FROM ab_tests
            WHERE delivery_id = ?
              AND reported_on <= ?
            """,
            (delivery_id, as_of)
        )

    # --------------------------------------
    # GET VIDEO SEGMENT METRICS
    # --------------------------------------

    def get_video_segments(self, delivery_id, as_of):
        """
        Retrieve video segment engagement
        available by the cutoff.
        """

        return self.query_database(
            "video_segment_metrics.sqlite",
            """
            SELECT *
            FROM video_segment_metrics
            WHERE delivery_id = ?
              AND reported_on <= ?
            ORDER BY segment_start_ms
            """,
            (delivery_id, as_of)
        )


# ==========================================
# MAIN PROGRAM
# ==========================================

if __name__ == "__main__":

    # Initialize data loader
    loader = CampaignDataLoader()

    # Load sample requests
    requests = loader.load_requests(sample=True)

    print("\n========== DATA LOADER TEST ==========")

    print("\nTotal sample requests:", len(requests))

    if not requests:

        print("No sample requests found.")

    else:

        # Select first request
        first_request = requests[0]

        print("\nCase ID:", first_request["case_id"])
        print("Campaign ID:", first_request["campaign_id"])
        print("Budget:", first_request["budget_usd"])
        print("Objective:", first_request["objective"])
        print("As Of:", first_request["as_of"])

        # FIX: Define scopes before using it
        scopes = loader.get_case_scopes(
            first_request["case_id"]
        )

        print("\nTotal eligible scopes:", len(scopes))

        # Analyze each eligible scope
        for scope in scopes:

            scope_id = scope["scope_id"]

            print("\n-----------------------------------")
            print("Scope ID:", scope_id)
            print("Region:", scope["region"])
            print("Maximum Spend:", scope["max_spend_usd"])
            print("-----------------------------------")

            # Retrieve deliveries
            deliveries = loader.get_deliveries(scope_id)

            print("Total deliveries:", len(deliveries))

            for delivery in deliveries:

                delivery_id = delivery["delivery_id"]
                ad_id = delivery["ad_id"]

                print("\nDelivery ID:", delivery_id)
                print("Ad ID:", ad_id)
                print("Spend:", delivery["spend_usd"])
                print("Impressions:", delivery["impressions"])
                print("Clicks:", delivery["clicks"])

                # Retrieve ad details
                ads = loader.get_ad(ad_id)

                print("Ad Details:", ads)

                # Retrieve outcomes
                outcomes = loader.get_outcomes(
                    delivery_id,
                    first_request["as_of"]
                )

                print("Outcome Reports:", outcomes)

                # Retrieve secondary metrics
                secondary = loader.get_secondary_metrics(
                    delivery_id,
                    first_request["as_of"]
                )

                print("Secondary Reports:", secondary)

                # Retrieve A/B comparisons
                comparisons = loader.get_ab_tests(
                    delivery_id,
                    first_request["as_of"]
                )

                print("A/B Test Records:", comparisons)

                # Retrieve video segment metrics
                segments = loader.get_video_segments(
                    delivery_id,
                    first_request["as_of"]
                )

                print("Video Segments:", segments)

            # Retrieve ad limits
            limits = loader.get_ad_limits(
                scope_id,
                first_request["as_of"]
            )

            print("\nAd Spending Limits:", limits)

    print("\n========== DATA LOADER TEST COMPLETED ==========")