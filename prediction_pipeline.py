import joblib

from feature_builder import FeatureBuilder
from behaviour_engine import BehaviourEngine
from aspe import AdaptiveSellerProtectionEngine


class TrustLensPredictionPipeline:

    def __init__(self):

        # ==========================================
        # Feature Builder
        # ==========================================

        self.feature_builder = FeatureBuilder()


        # ==========================================
        # Behaviour Engine
        # ==========================================

        self.behaviour_engine = BehaviourEngine()


        # ==========================================
        # ASPE
        # ==========================================

        self.aspe = AdaptiveSellerProtectionEngine()


        # ==========================================
        # E1 Isolation Forest
        # ==========================================

        self.e1_model = joblib.load(
            "trustlens_e1_final_model.pkl"
        )


        print("TrustLens Prediction Pipeline initialized.")
        print("E1 model loaded successfully.")


    # =================================================
    # BEHAVIOUR ENGINE
    # =================================================

    def calculate_behaviour(self, customer):

        # -------------------------------------------------
        # Build features first.
        #
        # FeatureBuilder calculates derived features such
        # as:
        #
        # return_rate_score
        # lifetime_return_score
        #
        # from the raw customer inputs.
        # -------------------------------------------------

        features = self.feature_builder.build_features(
            customer
        )


        # -------------------------------------------------
        # Copy the derived RBS values back into the
        # customer dictionary for BehaviourEngine.
        # -------------------------------------------------

        customer["return_rate_score"] = float(
            features["return_rate_score"].iloc[0]
        )

        customer["lifetime_return_score"] = float(
            features["lifetime_return_score"].iloc[0]
        )


        # -------------------------------------------------
        # Now calculate Behaviour scores
        # -------------------------------------------------

        scores = self.behaviour_engine.generate_behaviour_scores(
            customer
        )


        return scores


    # =================================================
    # E1 ISOLATION FOREST
    # =================================================

    def predict_e1(self, customer):

        # Build the 41 features required by E1
        features = self.feature_builder.build_features(
            customer
        )


        # E1 prediction
        prediction = self.e1_model.predict(
            features
        )[0]


        # E1 decision score
        decision_score = self.e1_model.decision_function(
            features
        )[0]


        # Convert Isolation Forest result
        if prediction == -1:

            risk = "High Risk"

        else:

            risk = "Normal"


        return {

            "prediction": int(
                prediction
            ),

            "risk": risk,

            "decision_score": float(
                decision_score
            )
        }


    # =================================================
    # COMPLETE CUSTOMER ANALYSIS
    # =================================================

    def analyze_customer(self, customer):

        # ---------------------------------------------
        # 1. E1
        # ---------------------------------------------

        e1_result = self.predict_e1(
            customer
        )


        # ---------------------------------------------
        # 2. Behaviour Engine
        # ---------------------------------------------

        behaviour_scores = self.calculate_behaviour(
            customer
        )


        # ---------------------------------------------
        # 3. CTI
        # ---------------------------------------------

        cti = behaviour_scores["CTI"]


        # ---------------------------------------------
        # 4. ASPE
        # ---------------------------------------------

        aspe_result = self.aspe.evaluate(
            cti,
            e1_result["risk"]
        )


        # ---------------------------------------------
        # 5. Complete result
        # ---------------------------------------------

        return {

            "e1": e1_result,

            "behaviour": behaviour_scores,

            "aspe": aspe_result
        }