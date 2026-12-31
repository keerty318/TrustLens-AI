import joblib
import pandas as pd


class BehaviourEngine:


    def __init__(self):

        # ==========================================
        # LOAD SAVED SCALERS
        # ==========================================

        self.rbs_scaler = joblib.load("rbs_scaler.pkl")

        self.cis_scaler = joblib.load("cis_scaler.pkl")

        self.pes_scaler = joblib.load("pes_scaler.pkl")


    # =================================================
    # RBS - RETURN BEHAVIOUR SCORE
    # =================================================

    def calculate_rbs(self, customer):

        return_rate_score = customer["return_rate_score"]

        lifetime_return_score = customer["lifetime_return_score"]

        rbs = (
            return_rate_score
            + lifetime_return_score
        ) / 2

        return rbs


    # =================================================
    # AIS - ACCOUNT INTEGRITY SCORE
    # =================================================

    def calculate_ais(self, customer):

        multiple_accounts_score = (
            1 - customer["multiple_accounts_flag"]
        )

        refund_account_score = (
            1 - customer["refund_to_different_account"]
        )

        address_change_score = (
            1 - customer["address_change_before_delivery"]
        )

        ais = (
            multiple_accounts_score
            + refund_account_score
            + address_change_score
        ) / 3

        return ais


    # =================================================
    # CIS - CUSTOMER INTERACTION SCORE
    # =================================================

    def calculate_cis(self, customer):

        previous_dispute_count = (
            customer["previous_dispute_count"]
        )

        customer_support_contacts = (
            customer["customer_support_contacts"]
        )


        # ---------------------------------------------
        # CIS scaler was fitted using TWO features
        # ---------------------------------------------

        cis_data = pd.DataFrame(
            [[
                previous_dispute_count,
                customer_support_contacts
            ]],
            columns=[
                "previous_dispute_count",
                "customer_support_contacts"
            ]
        )


        # ---------------------------------------------
        # Scale using saved scaler
        # ---------------------------------------------

        cis_scaled = self.cis_scaler.transform(
            cis_data
        )[0]


        dispute_scaled = cis_scaled[0]

        support_scaled = cis_scaled[1]


        # ---------------------------------------------
        # Convert to positive trust scores
        # ---------------------------------------------

        dispute_score = 1 - dispute_scaled

        support_score = 1 - support_scaled


        # ---------------------------------------------
        # CIS
        # ---------------------------------------------

        cis = (
            dispute_score
            + support_score
        ) / 2

        return cis


    # =================================================
    # RES - RETURN EVIDENCE SCORE
    # =================================================

    def calculate_res(self, customer):

        tracking_score = (
            customer["tracking_number_valid"]
        )

        opened_item_score = (
            1 - customer["item_returned_opened"]
        )

        photo_score = (
            customer["photo_evidence_provided"]
        )


        res = (
            tracking_score
            + opened_item_score
            + photo_score
        ) / 3

        return res


    # =================================================
    # PES - PURCHASE & ENGAGEMENT SCORE
    # =================================================

    def calculate_pes(self, customer):

        wishlist_to_cart_time = (
            customer["wishlist_to_cart_time_hrs"]
        )


        # ---------------------------------------------
        # PES scaler was fitted using ONE feature
        # ---------------------------------------------

        pes_data = pd.DataFrame(
            [[wishlist_to_cart_time]],
            columns=[
                "wishlist_to_cart_time_hrs"
            ]
        )


        purchase_scaled = (
            self.pes_scaler
            .transform(pes_data)[0][0]
        )


        purchase_deliberation_score = (
            purchase_scaled
        )


        promotion_score = (
            1 - customer["discount_used"]
        )


        engagement_score = (
            customer["review_left_after_return"]
        )


        pes = (
            purchase_deliberation_score
            + promotion_score
            + engagement_score
        ) / 3

        return pes


    # =================================================
    # CTI - CUSTOMER TRUST INDEX
    # =================================================

    def calculate_cti(
        self,
        rbs,
        ais,
        cis,
        res,
        pes
    ):

        cti = (
            rbs
            + ais
            + cis
            + res
            + pes
        ) / 5

        return cti


    # =================================================
    # GENERATE ALL BEHAVIOUR SCORES
    # =================================================

    def generate_behaviour_scores(self, customer):

        # ---------------------------------------------
        # 1. Return Behaviour
        # ---------------------------------------------

        rbs = self.calculate_rbs(
            customer
        )


        # ---------------------------------------------
        # 2. Account Integrity
        # ---------------------------------------------

        ais = self.calculate_ais(
            customer
        )


        # ---------------------------------------------
        # 3. Customer Interaction
        # ---------------------------------------------

        cis = self.calculate_cis(
            customer
        )


        # ---------------------------------------------
        # 4. Return Evidence
        # ---------------------------------------------

        res = self.calculate_res(
            customer
        )


        # ---------------------------------------------
        # 5. Purchase & Engagement
        # ---------------------------------------------

        pes = self.calculate_pes(
            customer
        )


        # ---------------------------------------------
        # 6. Customer Trust Index
        # ---------------------------------------------

        cti = self.calculate_cti(
            rbs,
            ais,
            cis,
            res,
            pes
        )


        # ---------------------------------------------
        # RETURN RESULTS
        # ---------------------------------------------

        return {

            "RBS": round(rbs, 4),

            "AIS": round(ais, 4),

            "CIS": round(cis, 4),

            "RES": round(res, 4),

            "PES": round(pes, 4),

            "CTI": round(cti, 4)
        }




