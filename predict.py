import joblib
import pandas as pd


class TrustLensPredictor:

    def __init__(self):

        # ====================================================
        # FINAL E1 MODEL
        # ====================================================

        self.model = joblib.load(
            "trustlens_e1_final_model.pkl"
        )

        # ====================================================
        # FINAL FEATURES USED BY E1
        # ====================================================

        self.feature_names = joblib.load(
            "trustlens_e1_final_features.pkl"
        )

    def predict(self, customer_data):

        # ====================================================
        # CHECK REQUIRED MODEL FEATURES
        # ====================================================

        missing_features = [
            feature
            for feature in self.feature_names
            if feature not in customer_data
        ]

        if missing_features:

            raise ValueError(
                f"Missing model features: {missing_features}"
            )

        # ====================================================
        # CREATE DATAFRAME IN EXACT TRAINING FEATURE ORDER
        # ====================================================

        df = pd.DataFrame(
            [
                [
                    customer_data[feature]
                    for feature in self.feature_names
                ]
            ],
            columns=self.feature_names
        )

        # ====================================================
        # FINAL E1 PREDICTION
        # ====================================================

        prediction = self.model.predict(df)[0]

        # Higher value = more anomalous
        anomaly_score = (
            -self.model.decision_function(df)[0]
        )

        # ====================================================
        # RISK CLASSIFICATION
        # ====================================================

        if prediction == -1:

            risk = "High Risk"

        else:

            risk = "Normal"

        # ====================================================
        # RETURN RESULT
        # ====================================================

        return {

            "risk": risk,

            "prediction": int(
                prediction
            ),

            "anomaly_score": round(
                float(anomaly_score),
                4
            )
        }