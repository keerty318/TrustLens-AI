class EnforcementEngine:
    """
    Converts the ASPE trust level into an application-level
    enforcement policy for simulated customer actions.
    """

    def generate_policy(self, trust_level):
        """
        Generate enforcement policy based on the trust level
        produced by ASPE.
        """

        if trust_level == "High Trust":
            return {
                "account_status": "Active",
                "orders_enabled": 1,
                "returns_enabled": 1,
                "cod_enabled": 1,
                "high_value_products_enabled": 1,
                "verification_required": 0
            }

        elif trust_level == "Medium Trust":
            return {
                "account_status": "Active",
                "orders_enabled": 1,
                "returns_enabled": 1,
                "cod_enabled": 1,
                "high_value_products_enabled": 1,
                "verification_required": 1
            }

        elif trust_level == "Low Trust":
            return {
                "account_status": "Active",
                "orders_enabled": 1,
                "returns_enabled": 0,
                "cod_enabled": 0,
                "high_value_products_enabled": 0,
                "verification_required": 1
            }

        elif trust_level == "Critical Trust":
            return {
                "account_status": "Frozen",
                "orders_enabled": 0,
                "returns_enabled": 0,
                "cod_enabled": 0,
                "high_value_products_enabled": 0,
                "verification_required": 1
            }

        else:
            raise ValueError(
                f"Unknown trust level: {trust_level}"
            )