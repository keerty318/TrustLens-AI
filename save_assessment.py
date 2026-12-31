from datetime import datetime

from dbconnector import get_db_connection


def save_assessment(customer_id, result):

    conn = get_db_connection()
    cursor = conn.cursor()

    try:

        # ==============================================
        # Behaviour scores
        # ==============================================

        behaviour = result["behaviour"]

        rbs = float(behaviour["RBS"])
        ais = float(behaviour["AIS"])
        cis = float(behaviour["CIS"])
        res = float(behaviour["RES"])
        pes = float(behaviour["PES"])
        cti = float(behaviour["CTI"])

        # ==============================================
        # Isolation Forest
        # ==============================================

        e1 = result["e1"]

        # Actual Isolation Forest prediction
        # -1 = Anomaly / High Risk
        #  1 = Normal
        prediction = int(
            e1["prediction"]
        )

        decision_score = float(
            e1["decision_score"]
        )

        # Risk label is still available from E1
        risk = str(
            e1["risk"]
        )

        # ==============================================
        # ASPE
        # ==============================================

        aspe = result["aspe"]

        trust_level = str(
            aspe["trust_level"]
        )

        recommended_action = "\n".join(
            str(action)
            for action in aspe["actions"]
        )

        # ==============================================
        # Model version
        # ==============================================

        model_version = "E1_IF_v1"

        # ==============================================
        # INSERT ASSESSMENT
        # ==============================================

        sql = """
            INSERT INTO trust_assessments
            (
                customer_id,
                assessment_date,
                rbs,
                ais,
                cis,
                res,
                pes,
                cti,
                anomaly_prediction,
                anomaly_score,
                trust_level,
                recommended_action,
                model_version
            )
            VALUES
            (
                %s, %s, %s, %s, %s, %s, %s,
                %s, %s, %s, %s, %s, %s
            )
        """

        values = (
            customer_id,
            datetime.now(),
            rbs,
            ais,
            cis,
            res,
            pes,
            cti,

            # Store actual Isolation Forest prediction
            prediction,

            decision_score,
            trust_level,
            recommended_action,
            model_version
        )

        cursor.execute(
            sql,
            values
        )

        conn.commit()

        assessment_id = cursor.lastrowid

        return assessment_id

    finally:

        cursor.close()
        conn.close()