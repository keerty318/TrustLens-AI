class AdaptiveSellerProtectionEngine:

    def evaluate(self, cti, risk):

        # -----------------------------
        # Determine Trust Level
        # -----------------------------

        if cti >= 0.75:
            trust_level = "High Trust"

        elif cti >= 0.50:
            trust_level = "Medium Trust"

        elif cti >= 0.25:
            trust_level = "Low Trust"

        else:
            trust_level = "Critical Trust"

        # -----------------------------
        # Anomaly-based escalation
        # -----------------------------

        if risk == "High Risk":

            if trust_level == "High Trust":
                trust_level = "Medium Trust"

            elif trust_level == "Medium Trust":
                trust_level = "Low Trust"

            elif trust_level == "Low Trust":
                trust_level = "Critical Trust"

        # -----------------------------
        # Seller Protection Actions
        # -----------------------------

        if trust_level == "High Trust":

            actions = [
                "Full access",
                "Premium products visible",
                "All discounts available",
                "Instant return approval"
            ]

        elif trust_level == "Medium Trust":

            actions = [
                "Additional verification",
                "Transaction monitoring",
                "Controlled return/refund processing"
            ]

        elif trust_level == "Low Trust":

            actions = [
                "Hide premium/high-value products",
                "Disable COD",
                "Remove selected discounts",
                "Limit return requests",
                "Restrict flash-sale participation"
            ]

        else:

            actions = [
                "Temporarily freeze account",
                "Block new orders",
                "Restrict login until verification",
                "Restrict purchases",
                "Prevent repeated account creation"
            ]

        return {
            "cti": round(cti, 4),
            "risk": risk,
            "trust_level": trust_level,
            "actions": actions
        }