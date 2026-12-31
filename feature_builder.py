import joblib
import pandas as pd
from datetime import datetime

from behaviour_engine import BehaviourEngine


class FeatureBuilder:

    def __init__(self):

        # ==================================================
        # LOAD TRAINING-FITTED ENCODERS
        # ==================================================

        self.label_encoders = joblib.load(
            "trustlens_label_encoders.pkl"
        )

        # ==================================================
        # LOAD EXACT E1 FEATURE ORDER
        # ==================================================

        self.feature_names = joblib.load(
            "trustlens_e1_final_features.pkl"
        )

        # ==================================================
        # BEHAVIOUR ENGINE
        # ==================================================

        self.behaviour_engine = BehaviourEngine()

    # ==================================================
    # ENCODE CATEGORICAL VALUE
    # ==================================================

    def encode_category(self, column, value):

        encoder = self.label_encoders[column]

        return int(
            encoder.transform([value])[0]
        )

    # ==================================================
    # BUILD MODEL FEATURES
    # ==================================================

    def build_features(self, customer):

        # ==================================================
        # 1. ACCOUNT AGE
        # ==================================================

        created_date = pd.to_datetime(
            customer["account_created_date"]
        )

        assessment_date = pd.to_datetime(
            customer.get(
                "assessment_date",
                datetime.now()
            )
        )

        account_age_days = (
            assessment_date - created_date
        ).days

        # ==================================================
        # 2. ORDER DATE
        # ==================================================

        order_date = pd.to_datetime(
            customer["order_date"]
        )

        order_year = order_date.year
        order_month = order_date.month
        order_day = order_date.day

        # ==================================================
        # 3. RETURN DATE
        # ==================================================

        return_date = customer.get(
            "return_date"
        )

        if pd.isna(return_date) or return_date in [None, ""]:

            return_year = 0
            return_month = 0
            return_day = 0

        else:

            return_date = pd.to_datetime(
                return_date
            )

            return_year = return_date.year
            return_month = return_date.month
            return_day = return_date.day

        # ==================================================
        # 4. ENCODE CATEGORICAL FIELDS
        # ==================================================

        customer_segment = self.encode_category(
            "customer_segment",
            customer["customer_segment"]
        )

        country = self.encode_category(
            "country",
            customer["country"]
        )

        platform = self.encode_category(
            "platform",
            customer["platform"]
        )

        device_type = self.encode_category(
            "device_type",
            customer["device_type"]
        )

        payment_method = self.encode_category(
            "payment_method",
            customer["payment_method"]
        )

        product_category = self.encode_category(
            "product_category",
            customer["product_category"]
        )

        return_reason = self.encode_category(
            "return_reason",
            customer["return_reason"]
        )

        shipping_carrier = self.encode_category(
            "shipping_carrier",
            customer["shipping_carrier"]
        )

        # ==================================================
        # 5. RAW BEHAVIOURAL INPUTS
        # ==================================================

        return_rate_pct = float(
            customer["return_rate_pct"]
        )

        total_returns_lifetime = float(
            customer["total_returns_lifetime"]
        )

        # ==================================================
        # 6. RBS
        # USE TRAINING-FITTED RBS SCALER
        #
        # IMPORTANT:
        # Pass DataFrame with EXACT column names
        # to avoid sklearn feature-name warnings.
        # ==================================================

        rbs_input = pd.DataFrame(
            [[
                return_rate_pct,
                total_returns_lifetime
            ]],
            columns=[
                "return_rate_pct",
                "total_returns_lifetime"
            ]
        )

        rbs_scaled = (
            self.behaviour_engine
            .rbs_scaler
            .transform(rbs_input)[0]
        )

        return_rate_score = (
            1 - rbs_scaled[0]
        )

        lifetime_return_score = (
            1 - rbs_scaled[1]
        )

        RBS = (
            return_rate_score
            + lifetime_return_score
        ) / 2

        # ==================================================
        # 7. BEHAVIOUR ENGINE INPUT
        # ==================================================

        behaviour_input = {

            "return_rate_score":
                return_rate_score,

            "lifetime_return_score":
                lifetime_return_score,

            "multiple_accounts_flag":
                customer["multiple_accounts_flag"],

            "refund_to_different_account":
                customer["refund_to_different_account"],

            "address_change_before_delivery":
                customer["address_change_before_delivery"],

            "previous_dispute_count":
                customer["previous_dispute_count"],

            "customer_support_contacts":
                customer["customer_support_contacts"],

            "tracking_number_valid":
                customer["tracking_number_valid"],

            "item_returned_opened":
                customer["item_returned_opened"],

            "photo_evidence_provided":
                customer["photo_evidence_provided"],

            "wishlist_to_cart_time_hrs":
                customer["wishlist_to_cart_time_hrs"],

            "discount_used":
                customer["discount_used"],

            "review_left_after_return":
                customer["review_left_after_return"]
        }

        # ==================================================
        # 8. GENERATE BEHAVIOUR SCORES
        # ==================================================

        behaviour_scores = (
            self.behaviour_engine
            .generate_behaviour_scores(
                behaviour_input
            )
        )

        # ==================================================
        # 9. INDIVIDUAL BEHAVIOURAL FEATURES
        # ==================================================

        # --------------------------------------------------
        # AIS
        # --------------------------------------------------

        multiple_accounts_score = (
            1 - customer["multiple_accounts_flag"]
        )

        refund_account_score = (
            1 - customer["refund_to_different_account"]
        )

        address_change_score = (
            1 - customer["address_change_before_delivery"]
        )

        # --------------------------------------------------
        # CIS
        # --------------------------------------------------

        cis_input = pd.DataFrame(
            [[
                customer["previous_dispute_count"],
                customer["customer_support_contacts"]
            ]],
            columns=[
                "previous_dispute_count",
                "customer_support_contacts"
            ]
        )

        cis_scaled = (
            self.behaviour_engine
            .cis_scaler
            .transform(cis_input)[0]
        )

        dispute_score = (
            1 - cis_scaled[0]
        )

        support_score = (
            1 - cis_scaled[1]
        )

        # --------------------------------------------------
        # RES
        # --------------------------------------------------

        tracking_score = (
            customer["tracking_number_valid"]
        )

        opened_item_score = (
            1 - customer["item_returned_opened"]
        )

        photo_score = (
            customer["photo_evidence_provided"]
        )

        # --------------------------------------------------
        # PES
        # --------------------------------------------------

        pes_input = pd.DataFrame(
            [[
                customer["wishlist_to_cart_time_hrs"]
            ]],
            columns=[
                "wishlist_to_cart_time_hrs"
            ]
        )

        pes_scaled = (
            self.behaviour_engine
            .pes_scaler
            .transform(pes_input)[0][0]
        )

        purchase_deliberation_score = (
            pes_scaled
        )

        promotion_score = (
            1 - customer["discount_used"]
        )

        engagement_score = (
            customer["review_left_after_return"]
        )

        # ==================================================
        # 10. CREATE ALL 41 E1 FEATURES
        # ==================================================

        features = {

            "age":
                customer["age"],

            "account_age_days":
                account_age_days,

            "customer_segment":
                customer_segment,

            "country":
                country,

            "platform":
                platform,

            "device_type":
                device_type,

            "payment_method":
                payment_method,

            "product_category":
                product_category,

            "avg_order_value_usd":
                customer["avg_order_value_usd"],

            "refund_amount_requested_usd":
                customer["refund_amount_requested_usd"],

            "is_high_value_item":
                customer["is_high_value_item"],

            "days_to_return":
                customer["days_to_return"],

            "return_reason":
                return_reason,

            "total_orders_lifetime":
                customer["total_orders_lifetime"],

            "return_packaging_intact":
                customer["return_packaging_intact"],

            "shipping_carrier":
                shipping_carrier,

            "order_year":
                order_year,

            "order_month":
                order_month,

            "order_day":
                order_day,

            "return_year":
                return_year,

            "return_month":
                return_month,

            "return_day":
                return_day,

            "return_rate_score":
                return_rate_score,

            "lifetime_return_score":
                lifetime_return_score,

            "RBS":
                behaviour_scores["RBS"],

            "multiple_accounts_score":
                multiple_accounts_score,

            "refund_account_score":
                refund_account_score,

            "address_change_score":
                address_change_score,

            "AIS":
                behaviour_scores["AIS"],

            "dispute_score":
                dispute_score,

            "support_score":
                support_score,

            "CIS":
                behaviour_scores["CIS"],

            "tracking_score":
                tracking_score,

            "opened_item_score":
                opened_item_score,

            "photo_score":
                photo_score,

            "RES":
                behaviour_scores["RES"],

            "purchase_deliberation_score":
                purchase_deliberation_score,

            "promotion_score":
                promotion_score,

            "engagement_score":
                engagement_score,

            "PES":
                behaviour_scores["PES"],

            "CTI":
                behaviour_scores["CTI"]
        }

        # ==================================================
        # 11. RETURN EXACT E1 FEATURE ORDER
        # ==================================================

        feature_df = pd.DataFrame(
            [
                [
                    features[name]
                    for name in self.feature_names
                ]
            ],
            columns=self.feature_names
        )

        return feature_df