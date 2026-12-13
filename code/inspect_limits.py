from data_loader import CampaignDataLoader

loader = CampaignDataLoader()

# Load first sample request
requests = loader.load_requests(sample=True)
request = requests[0]

case_id = request["case_id"]
as_of = request["as_of"]

print("\n========== AD SPENDING LIMITS ==========")
print("Case ID:", case_id)
print("Budget:", request["budget_usd"])
print("As Of:", as_of)

# Get eligible scopes
scopes = loader.get_case_scopes(case_id)

for scope in scopes:

    scope_id = scope["scope_id"]

    print("\n--------------------------------")
    print("Region:", scope["region"])
    print("Scope ID:", scope_id)
    print("Scope Maximum Spend:", scope["max_spend_usd"])

    # Retrieve ad limits
    limits = loader.get_ad_limits(
        scope_id,
        as_of
    )

    if not limits:
        print("No ad-specific limits found.")
        continue

    for limit in limits:

        print("\nAd ID:", limit["ad_id"])
        print("Maximum Spend:", limit["max_spend_usd"])
        print("Remaining Capacity:", limit["remaining_capacity"])
        print("Effective On:", limit["effective_on"])
        print("Reported On:", limit["reported_on"])
        print("Reason:", limit["reason"])

print("\n========== INSPECTION COMPLETED ==========")