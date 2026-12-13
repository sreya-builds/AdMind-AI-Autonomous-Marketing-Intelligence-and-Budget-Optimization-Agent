from data_loader import CampaignDataLoader


class PerformanceAnalyzer:

    def __init__(self):
        self.loader = CampaignDataLoader()

    def calculate_cost_per_outcome(self, spend, outcomes):
        """
        Calculate advertising cost per confirmed outcome.
        """

        if outcomes is None or outcomes <= 0:
            return None

        return round(spend / outcomes, 2)

    def calculate_rate(self, numerator, denominator):
        """
        Calculate percentage rate.
        """

        if numerator is None or denominator is None:
            return None

        if denominator <= 0:
            return None

        return round(
            (numerator / denominator) * 100,
            2
        )

    def analyze_delivery(self, delivery, request):
        """
        Analyze one advertisement delivery.
        """

        delivery_id = delivery["delivery_id"]

        as_of = request["as_of"]
        success_event = request["success_event"]
        secondary_metric = request["secondary_metric"]

        # Get outcome reports
        outcomes = self.loader.get_outcomes(
            delivery_id,
            as_of
        )

        # Get secondary metric reports
        secondary_reports = self.loader.get_secondary_metrics(
            delivery_id,
            as_of
        )

        # -----------------------------------
        # STEP 1: Find qualifying outcomes
        # -----------------------------------

        qualifying_reports = [
            report
            for report in outcomes
            if report["event"] == success_event
        ]

        qualifying_reports.sort(
            key=lambda x: x["reported_on"],
            reverse=True
        )

        confirmed_outcomes = None
        outcome_status = "missing"

        if qualifying_reports:

            latest_outcome = qualifying_reports[0]

            confirmed_outcomes = latest_outcome["count"]

            if confirmed_outcomes is None:
                outcome_status = "pending"
            else:
                outcome_status = "reported"

        # -----------------------------------
        # STEP 2: Find secondary metric
        # -----------------------------------

        matching_secondary = [
            report
            for report in secondary_reports
            if report["metric"] == secondary_metric
        ]

        matching_secondary.sort(
            key=lambda x: x["reported_on"],
            reverse=True
        )

        secondary_rate = None

        if matching_secondary:

            latest_secondary = matching_secondary[0]

            secondary_rate = self.calculate_rate(
                latest_secondary["numerator"],
                latest_secondary["denominator"]
            )

        # -----------------------------------
        # STEP 3: Calculate cost per outcome
        # -----------------------------------

        spend = delivery["spend_usd"]

        cost_per_outcome = self.calculate_cost_per_outcome(
            spend,
            confirmed_outcomes
        )

        # -----------------------------------
        # STEP 4: Check secondary limit
        # -----------------------------------

        secondary_limit = float(
            request["secondary_limit_pct"]
        )

        secondary_operator = request["secondary_operator"]

        if secondary_rate is None:

            secondary_status = "pending"

        elif secondary_operator == "<=":

            secondary_status = (
                "pass"
                if secondary_rate <= secondary_limit
                else "fail"
            )

        elif secondary_operator == ">=":

            secondary_status = (
                "pass"
                if secondary_rate >= secondary_limit
                else "fail"
            )

        else:

            secondary_status = "unsupported_operator"

        # -----------------------------------
        # STEP 5: Return analysis results
        # -----------------------------------

        return {
            "delivery_id": delivery_id,
            "ad_id": delivery["ad_id"],
            "scope_id": delivery["scope_id"],
            "spend_usd": spend,
            "confirmed_outcomes": confirmed_outcomes,
            "outcome_status": outcome_status,
            "cost_per_outcome": cost_per_outcome,
            "secondary_rate_pct": secondary_rate,
            "secondary_status": secondary_status,
            "secondary_limit_pct": secondary_limit,
            "outcome_report_ids": [
                report["report_id"]
                for report in qualifying_reports
            ],
            "secondary_report_ids": [
                report["report_id"]
                for report in matching_secondary
            ]
        }


# ==========================================
# MAIN PROGRAM
# ==========================================

if __name__ == "__main__":

    # Initialize data loader
    loader = CampaignDataLoader()

    # Initialize performance analyzer
    analyzer = PerformanceAnalyzer()

    # Load sample marketing requests
    requests = loader.load_requests(sample=True)

    print("\nTotal sample requests:", len(requests))

    if not requests:
        print("No sample requests found.")

    else:

        # Select first marketing request
        request = requests[0]

        print("\nCase ID:", request["case_id"])
        print("Campaign ID:", request["campaign_id"])
        print("Budget:", request["budget_usd"])
        print("Objective:", request["objective"])
        print("As Of:", request["as_of"])

        # FIX: Define scopes before using it
        scopes = loader.get_case_scopes(
            request["case_id"]
        )

        print("\nTotal eligible scopes:", len(scopes))

        print("\n========== CAMPAIGN PERFORMANCE ==========")

        # Analyze each eligible scope
        for scope in scopes:

            print("\n-----------------------------------")
            print("Region:", scope["region"])
            print("Scope ID:", scope["scope_id"])
            print("Maximum Spend:", scope["max_spend_usd"])
            print("-----------------------------------")

            # Get delivery records
            deliveries = loader.get_deliveries(
                scope["scope_id"]
            )

            print("Total deliveries:", len(deliveries))

            # Analyze each delivery
            for delivery in deliveries:

                result = analyzer.analyze_delivery(
                    delivery,
                    request
                )

                print("\nDelivery ID:",
                      result["delivery_id"])

                print("Ad ID:",
                      result["ad_id"])

                print("Spend:",
                      result["spend_usd"])

                print("Confirmed Outcomes:",
                      result["confirmed_outcomes"])

                print("Outcome Status:",
                      result["outcome_status"])

                print("Cost Per Outcome:",
                      result["cost_per_outcome"])

                print("Secondary Rate:",
                      result["secondary_rate_pct"])

                print("Secondary Status:",
                      result["secondary_status"])

                print("Secondary Limit:",
                      result["secondary_limit_pct"])

                print("Outcome Evidence:",
                      result["outcome_report_ids"])

                print("Secondary Evidence:",
                      result["secondary_report_ids"])

        print("\n========== ANALYSIS COMPLETED ==========")