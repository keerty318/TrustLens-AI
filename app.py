import os
from dotenv import load_dotenv

load_dotenv()


from flask import Flask, render_template, request, redirect, url_for, session

from werkzeug.security import generate_password_hash, check_password_hash
from mysql.connector import Error, IntegrityError

from prediction_pipeline import TrustLensPredictionPipeline
from db_feature_builder import get_customer_data
from save_assessment import save_assessment
from dbconnector import get_db_connection
from enforcement_engine import EnforcementEngine


# ==========================================================
# FLASK APPLICATION
# ==========================================================

app = Flask(__name__)

# Secret key for login session
app.secret_key = os.environ["SECRET_KEY"]


# ==========================================================
# TRUSTLENS ML PIPELINE
# ==========================================================

pipeline = TrustLensPredictionPipeline()
enforcement_engine = EnforcementEngine()


# ==========================================================
# ENFORCEMENT POLICY
# ==========================================================

def apply_enforcement_policy(customer_id, trust_level):
    """Generate and store the ASPE enforcement policy."""

    policy = enforcement_engine.generate_policy(trust_level)

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute(
            """
            UPDATE customers
            SET
                account_status = %s,
                orders_enabled = %s,
                returns_enabled = %s,
                cod_enabled = %s,
                high_value_products_enabled = %s,
                verification_required = %s
            WHERE customer_id = %s
            """,
            (
                policy["account_status"],
                policy["orders_enabled"],
                policy["returns_enabled"],
                policy["cod_enabled"],
                policy["high_value_products_enabled"],
                policy["verification_required"],
                customer_id
            )
        )

        connection.commit()

        print("\n================================")
        print("ENFORCEMENT POLICY APPLIED")
        print("================================")
        print("Customer ID:", customer_id)
        print("Trust Level:", trust_level)
        print("Account Status:", policy["account_status"])
        print("Orders Enabled:", policy["orders_enabled"])
        print("Returns Enabled:", policy["returns_enabled"])
        print("COD Enabled:", policy["cod_enabled"])
        print("High-Value Products Enabled:", policy["high_value_products_enabled"])
        print("Verification Required:", policy["verification_required"])

        return policy

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()


# ==========================================================
# HOME
# ==========================================================

@app.route("/")
def home():

    return render_template(
        "landing.html"
    )


# ==========================================================
# LOGIN
# ==========================================================

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "GET":

        return render_template(
            "login.html"
        )

    email = request.form.get(
        "email",
        ""
    ).strip().lower()

    password = request.form.get(
        "password",
        ""
    )

    if not email or not password:

        return render_template(
            "login.html",
            error="Please enter your email and password."
        )

    connection = None
    cursor = None

    try:

        connection = get_db_connection()

        cursor = connection.cursor(
            dictionary=True
        )

        cursor.execute(
            """
            SELECT
                admin_id,
                name,
                email,
                password_hash
            FROM admin_users
            WHERE email = %s
            """,
            (email,)
        )

        admin = cursor.fetchone()

        if admin and check_password_hash(
            admin["password_hash"],
            password
        ):

            # --------------------------------------------------
            # STORE ADMIN DETAILS
            # --------------------------------------------------

            session["logged_in"] = True
            session["admin_id"] = admin["admin_id"]
            session["admin_name"] = admin["name"]
            session["email"] = admin["email"]

            # IMPORTANT:
            # Start a fresh customer-selection session
            session.pop(
                "selected_customer_id",
                None
            )

            return redirect(
                url_for("dashboard")
            )

        return render_template(
            "login.html",
            error="Invalid email or password."
        )

    except Error as e:

        print("\n================================")
        print("LOGIN DATABASE ERROR")
        print("================================")
        print(e)

        return render_template(
            "login.html",
            error="Unable to login. Please try again."
        )

    finally:

        if cursor:
            cursor.close()

        if connection:
            connection.close()


# ==========================================================
# REGISTER
# ==========================================================

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "GET":

        return render_template(
            "register.html"
        )

    full_name = request.form.get(
        "full_name",
        ""
    ).strip()

    email = request.form.get(
        "email",
        ""
    ).strip().lower()

    password = request.form.get(
        "password",
        ""
    )

    confirm_password = request.form.get(
        "confirm_password",
        ""
    )

    if (
        not full_name
        or not email
        or not password
        or not confirm_password
    ):

        return render_template(
            "register.html",
            error="Please fill all required fields."
        )

    if password != confirm_password:

        return render_template(
            "register.html",
            error="Passwords do not match."
        )

    if len(password) < 6:

        return render_template(
            "register.html",
            error="Password must be at least 6 characters long."
        )

    connection = None
    cursor = None

    try:

        connection = get_db_connection()

        cursor = connection.cursor()

        password_hash = generate_password_hash(
            password
        )

        cursor.execute(
            """
            INSERT INTO admin_users
            (
                name,
                email,
                password_hash
            )
            VALUES
            (
                %s,
                %s,
                %s
            )
            """,
            (
                full_name,
                email,
                password_hash
            )
        )

        connection.commit()

        print("\n================================")
        print("ADMIN REGISTRATION SUCCESSFUL")
        print("================================")
        print("Name:", full_name)
        print("Email:", email)

        return redirect(
            url_for("login")
        )

    except IntegrityError:

        return render_template(
            "register.html",
            error="An account with this email already exists."
        )

    except Error as e:

        print("\n================================")
        print("REGISTRATION DATABASE ERROR")
        print("================================")
        print(e)

        return render_template(
            "register.html",
            error="Unable to create account. Please try again."
        )

    finally:

        if cursor:
            cursor.close()

        if connection:
            connection.close()


# ==========================================================
# LOGOUT
# ==========================================================

@app.route("/logout")
def logout():

    # Clear everything including selected customer
    session.clear()

    return redirect(
        url_for("login")
    )


# ==========================================================
# LOGIN PROTECTION
# ==========================================================

def is_logged_in():

    return session.get(
        "logged_in",
        False
    )


# ==========================================================
# DASHBOARD
# ==========================================================

@app.route("/dashboard")
def dashboard():

    if not is_logged_in():

        return redirect(
            url_for("login")
        )

    # ======================================================
    # GET THE CUSTOMER SELECTED DURING THIS SESSION
    # ======================================================

    selected_customer_id = session.get(
        "selected_customer_id"
    )

    # ------------------------------------------------------
    # If no customer has been selected yet,
    # send admin to Customer Analysis.
    # ------------------------------------------------------

    if not selected_customer_id:

        return redirect(
            url_for("customer_analysis")
        )

    connection = None
    cursor = None

    try:

        connection = get_db_connection()

        cursor = connection.cursor(
            dictionary=True
        )

        # ==================================================
        # TOTAL CUSTOMERS
        # ==================================================

        cursor.execute(
            """
            SELECT COUNT(*) AS total_customers
            FROM customers
            """
        )

        total_customers = cursor.fetchone()[
            "total_customers"
        ]

        # ==================================================
        # TOTAL ASSESSMENTS
        # ==================================================

        cursor.execute(
            """
            SELECT COUNT(*) AS total_assessments
            FROM trust_assessments
            """
        )

        total_assessments = cursor.fetchone()[
            "total_assessments"
        ]

        # ==================================================
        # HIGH RISK ASSESSMENTS
        # ==================================================

        cursor.execute(
            """
            SELECT COUNT(*) AS high_risk
            FROM trust_assessments
            WHERE LOWER(
                COALESCE(anomaly_prediction, '')
            ) LIKE '%high%'
            OR LOWER(
                COALESCE(trust_level, '')
            ) IN (
                'low trust',
                'critical',
                'low',
                'critical trust'
            )
            """
        )

        high_risk = cursor.fetchone()[
            "high_risk"
        ]

        # ==================================================
        # AVERAGE CTI
        # ==================================================

        cursor.execute(
            """
            SELECT AVG(cti) AS average_cti
            FROM trust_assessments
            """
        )

        average_cti_result = cursor.fetchone()

        average_cti = average_cti_result[
            "average_cti"
        ]

        if average_cti is None:

            average_cti = 0

        else:

            average_cti = float(
                average_cti
            )

            if average_cti <= 1:

                average_cti *= 100

        # ==================================================
        # SELECTED CUSTOMER'S LATEST ASSESSMENT
        # ==================================================

        cursor.execute(
            """
            SELECT
                ta.assessment_id,
                ta.customer_id,
                ta.assessment_date,

                ta.rbs,
                ta.ais,
                ta.cis,
                ta.res,
                ta.pes,
                ta.cti,

                ta.anomaly_prediction,
                ta.anomaly_score,

                ta.trust_level,
                ta.recommended_action,
                ta.model_version,

                c.customer_name,
                c.email,
                c.phone,
                c.age,
                c.country,
                c.customer_segment,
                c.platform,
                c.device_type

            FROM trust_assessments ta

            INNER JOIN customers c
                ON ta.customer_id = c.customer_id

            WHERE ta.customer_id = %s

            ORDER BY
                ta.assessment_date DESC,
                ta.assessment_id DESC

            LIMIT 1
            """,
            (
                selected_customer_id,
            )
        )

        latest_assessment = cursor.fetchone()

        # ==================================================
        # SELECTED CUSTOMER CHART DATA
        # ==================================================

        cursor.execute(
            """
            SELECT
                assessment_date,
                cti

            FROM trust_assessments

            WHERE customer_id = %s

            ORDER BY
                assessment_date DESC,
                assessment_id DESC

            LIMIT 12
            """,
            (
                selected_customer_id,
            )
        )

        chart_rows = cursor.fetchall()

        # Oldest → newest
        chart_rows.reverse()

        chart_labels = []
        chart_values = []

        for row in chart_rows:

            if row["assessment_date"]:

                chart_labels.append(
                    row["assessment_date"].strftime(
                        "%d %b"
                    )
                )

            else:

                chart_labels.append("")

            cti_value = row["cti"]

            if cti_value is None:

                cti_value = 0

            else:

                cti_value = float(
                    cti_value
                )

                if cti_value <= 1:

                    cti_value *= 100

            chart_values.append(
                round(
                    cti_value,
                    2
                )
            )

        # ==================================================
        # TRUST LEVEL DISTRIBUTION
        # ==================================================

        cursor.execute(
            """
            SELECT
                trust_level,
                COUNT(*) AS count

            FROM trust_assessments

            WHERE customer_id = %s

            GROUP BY trust_level
            """,
            (
                selected_customer_id,
            )
        )

        trust_rows = cursor.fetchall()

        trust_distribution = {}

        for row in trust_rows:

            level = row["trust_level"]

            if not level:

                level = "Unknown"

            trust_distribution[level] = row["count"]

        # ==================================================
        # SEND DATA TO DASHBOARD
        # ==================================================

        return render_template(
            "dashboard.html",

            total_customers=total_customers,

            total_assessments=total_assessments,

            high_risk=high_risk,

            average_cti=round(
                average_cti,
                2
            ),

            latest_assessment=latest_assessment,

            chart_labels=chart_labels,

            chart_values=chart_values,

            trust_distribution=trust_distribution
        )

    except Error as e:

        print("\n================================")
        print("DASHBOARD DATABASE ERROR")
        print("================================")
        print(e)

        return render_template(
            "dashboard.html",

            total_customers=0,

            total_assessments=0,

            high_risk=0,

            average_cti=0,

            latest_assessment=None,

            chart_labels=[],

            chart_values=[],

            trust_distribution={},

            error="Unable to load dashboard data."
        )

    finally:

        if cursor:
            cursor.close()

        if connection:
            connection.close()


# ==========================================================
# CUSTOMER ANALYSIS PAGE
# ==========================================================

@app.route("/customer_analysis")
def customer_analysis():

    if not is_logged_in():

        return redirect(
            url_for("login")
        )

    connection = None
    cursor = None

    try:

        connection = get_db_connection()

        cursor = connection.cursor(
            dictionary=True
        )

        cursor.execute(
            """
            SELECT
                customer_id,
                customer_name,
                email,
                phone,
                age,
                country,
                customer_segment,
                platform,
                device_type

            FROM customers

            ORDER BY customer_id
            """
        )

        customers = cursor.fetchall()

        print("\n================================")
        print("CUSTOMERS LOADED FOR ANALYSIS")
        print("================================")

        print(
            "Total customers:",
            len(customers)
        )

        return render_template(
            "customer_analysis.html",
            customers=customers
        )

    except Error as e:

        print("\n================================")
        print("CUSTOMER ANALYSIS DATABASE ERROR")
        print("================================")
        print(e)

        return render_template(
            "customer_analysis.html",
            customers=[],
            error="Unable to load customers from database."
        )

    finally:

        if cursor:
            cursor.close()

        if connection:
            connection.close()


# ==========================================================
# ANALYZE CUSTOMER
# ==========================================================

@app.route(
    "/analyze_customer",
    methods=["POST"]
)
def analyze_customer():

    if not is_logged_in():

        return redirect(
            url_for("login")
        )

    connection = None
    cursor = None

    try:

        # ==================================================
        # GET CUSTOMER ID
        # ==================================================

        customer_id = request.form.get(
            "customer_id"
        )

        if not customer_id:

            return redirect(
                url_for("customer_analysis")
            )

        customer_id = int(
            customer_id
        )

        print("\n================================")
        print("CUSTOMER ANALYSIS")
        print("================================")

        print(
            "Customer ID:",
            customer_id
        )

        # ==================================================
        # GET MODEL CUSTOMER DATA
        # ==================================================

        customer = get_customer_data(
            customer_id
        )

        if not customer:

            return redirect(
                url_for("customer_analysis")
            )

        print(
            "Customer data loaded successfully."
        )

        # ==================================================
        # RUN EXISTING TRUSTLENS ML PIPELINE
        # ==================================================

        result = pipeline.analyze_customer(
            customer
        )

        print(
            "TrustLens analysis completed successfully."
        )

        # ==================================================
        # APPLY ASPE ENFORCEMENT POLICY
        # ==================================================

        aspe_result = result.get("aspe", {})
        trust_level = aspe_result.get("trust_level")

        if not trust_level:
            raise ValueError(
                "ASPE trust level was not returned by the prediction pipeline."
            )

        enforcement_policy = apply_enforcement_policy(
            customer_id,
            trust_level
        )

        result["enforcement"] = enforcement_policy

        # ==================================================
        # SAVE ASSESSMENT
        # ==================================================

        assessment_id = save_assessment(
            customer_id,
            result
        )

        print(
            "Assessment saved successfully."
        )

        print(
            "Assessment ID:",
            assessment_id
        )

        # ==================================================
        # REMEMBER SELECTED CUSTOMER
        # ==================================================

        session["selected_customer_id"] = customer_id

        # ==================================================
        # FETCH ORIGINAL CUSTOMER PROFILE
        # ==================================================

        connection = get_db_connection()

        cursor = connection.cursor(
            dictionary=True
        )

        cursor.execute(
            """
            SELECT
                customer_id,
                customer_name,
                email,
                phone,
                age,
                country,
                customer_segment,
                platform,
                device_type

            FROM customers

            WHERE customer_id = %s
            """,
            (
                customer_id,
            )
        )

        customer_profile = cursor.fetchone()

        if customer_profile:

            print(
                "Customer profile loaded successfully."
            )

        else:

            print(
                "WARNING: Customer profile not found."
            )

        # ==================================================
        # DISPLAY RESULT
        # ==================================================

        return render_template(
            "customer_analysis.html",

            customers=[],

            result=result,

            customer=customer_profile,

            customer_id=customer_id,

            assessment_id=assessment_id,

            enforcement_policy=enforcement_policy
        )

    except ValueError:

        return redirect(
            url_for("customer_analysis")
        )

    except Exception as e:

        print("\n================================")
        print("TRUSTLENS ERROR")
        print("================================")
        print(e)

        return render_template(
            "customer_analysis.html",

            customers=[],

            error=str(e)
        )

    finally:

        if cursor:
            cursor.close()

        if connection:
            connection.close()


# ==========================================================
# CLEAR SELECTED CUSTOMER
# ==========================================================

@app.route("/clear_customer")
def clear_customer():

    if not is_logged_in():

        return redirect(
            url_for("login")
        )

    # Remove currently selected customer
    session.pop(
        "selected_customer_id",
        None
    )

    return redirect(
        url_for("customer_analysis")
    )


# ==========================================================
# BEHAVIOUR ANALYTICS
# ==========================================================

@app.route("/behaviour_analytics")
def behaviour_analytics():

    if not is_logged_in():

        return redirect(
            url_for("login")
        )

    # ======================================================
    # GET CURRENTLY SELECTED CUSTOMER
    # ======================================================

    selected_customer_id = session.get(
        "selected_customer_id"
    )

    # ------------------------------------------------------
    # No customer selected
    # ------------------------------------------------------

    if not selected_customer_id:

        return redirect(
            url_for("customer_analysis")
        )

    connection = None
    cursor = None

    try:

        connection = get_db_connection()

        cursor = connection.cursor(
            dictionary=True
        )

        # ==================================================
        # GET LATEST ASSESSMENT FOR SELECTED CUSTOMER
        # ==================================================

        cursor.execute(
            """
            SELECT

                ta.assessment_id,
                ta.customer_id,
                ta.assessment_date,

                ta.rbs,
                ta.ais,
                ta.cis,
                ta.res,
                ta.pes,
                ta.cti,

                ta.anomaly_prediction,
                ta.anomaly_score,

                ta.trust_level,
                ta.recommended_action,
                ta.model_version,

                c.customer_name,
                c.email,
                c.phone,
                c.age,
                c.country,
                c.customer_segment,
                c.platform,
                c.device_type

            FROM trust_assessments ta

            INNER JOIN customers c
                ON ta.customer_id = c.customer_id

            WHERE ta.customer_id = %s

            ORDER BY
                ta.assessment_date DESC,
                ta.assessment_id DESC

            LIMIT 1
            """,
            (
                selected_customer_id,
            )
        )

        assessment = cursor.fetchone()

        # ==================================================
        # IF CUSTOMER HAS NO ASSESSMENT
        # ==================================================

        if not assessment:

            return render_template(
                "behaviour_analytics.html",

                assessment=None,

                chart_labels=[],

                chart_values=[]
            )

        # ==================================================
        # GET CUSTOMER'S ASSESSMENT HISTORY
        # ==================================================

        cursor.execute(
            """
            SELECT
                assessment_date,
                cti

            FROM trust_assessments

            WHERE customer_id = %s

            ORDER BY
                assessment_date DESC,
                assessment_id DESC

            LIMIT 12
            """,
            (
                selected_customer_id,
            )
        )

        chart_rows = cursor.fetchall()

        # Oldest → newest
        chart_rows.reverse()

        chart_labels = []
        chart_values = []

        for row in chart_rows:

            # --------------------------------------------------
            # DATE
            # --------------------------------------------------

            if row["assessment_date"]:

                chart_labels.append(
                    row["assessment_date"].strftime(
                        "%d %b"
                    )
                )

            else:

                chart_labels.append(
                    ""
                )

            # --------------------------------------------------
            # CTI
            # --------------------------------------------------

            cti_value = row["cti"]

            if cti_value is None:

                cti_value = 0

            else:

                cti_value = float(
                    cti_value
                )

                # Database CTI is normally 0–1.
                # Chart needs 0–100.
                if cti_value <= 1:

                    cti_value *= 100

            chart_values.append(
                round(
                    cti_value,
                    2
                )
            )

        # ==================================================
        # SEND REAL DATA TO JINJA TEMPLATE
        # ==================================================

        return render_template(
            "behaviour_analytics.html",

            assessment=assessment,

            chart_labels=chart_labels,

            chart_values=chart_values
        )

    except Error as e:

        print("\n================================")
        print("BEHAVIOUR ANALYTICS DATABASE ERROR")
        print("================================")
        print(e)

        return render_template(
            "behaviour_analytics.html",

            assessment=None,

            chart_labels=[],

            chart_values=[],

            error="Unable to load behaviour analytics."
        )

    finally:

        if cursor:
            cursor.close()

        if connection:
            connection.close()


# ==========================================================
# SELLER PROTECTION
# ==========================================================

@app.route("/seller_protection")
def seller_protection():

    if not is_logged_in():

        return redirect(
            url_for("login")
        )

    selected_customer_id = session.get(
        "selected_customer_id"
    )

    if not selected_customer_id:

        return redirect(
            url_for("customer_analysis")
        )

    connection = None
    cursor = None

    try:

        connection = get_db_connection()

        cursor = connection.cursor(
            dictionary=True
        )

        cursor.execute(
            """
            SELECT

                ta.assessment_id,
                ta.customer_id,
                ta.assessment_date,

                ta.rbs,
                ta.ais,
                ta.cis,
                ta.res,
                ta.pes,
                ta.cti,

                ta.anomaly_prediction,
                ta.anomaly_score,

                ta.trust_level,
                ta.recommended_action,
                ta.model_version,

                c.customer_name,
                c.customer_segment,
                c.platform

            FROM trust_assessments ta

            INNER JOIN customers c
                ON ta.customer_id = c.customer_id

            WHERE ta.customer_id = %s

            ORDER BY
                ta.assessment_date DESC,
                ta.assessment_id DESC

            LIMIT 1
            """,
            (
                selected_customer_id,
            )
        )

        assessment = cursor.fetchone()

        return render_template(
            "seller_protection.html",
            assessment=assessment
        )

    except Error as e:

        print("\n================================")
        print("SELLER PROTECTION DATABASE ERROR")
        print("================================")
        print(e)

        return render_template(
            "seller_protection.html",
            assessment=None,
            error="Unable to load seller protection data."
        )

    finally:

        if cursor:
            cursor.close()

        if connection:
            connection.close()


# ==========================================================
# SIMULATED CUSTOMER ACTION ENFORCEMENT
# ==========================================================


def get_customer_policy(customer_id):
    """
    Fetch the current enforcement policy of a customer.
    """

    connection = None
    cursor = None

    try:
        connection = get_db_connection()

        cursor = connection.cursor(
            dictionary=True
        )

        cursor.execute(
            """
            SELECT
                customer_id,
                customer_name,
                account_status,
                orders_enabled,
                returns_enabled,
                cod_enabled,
                high_value_products_enabled,
                verification_required
            FROM customers
            WHERE customer_id = %s
            """,
            (
                customer_id,
            )
        )

        return cursor.fetchone()

    finally:

        if cursor:
            cursor.close()

        if connection:
            connection.close()


# ==========================================================
# SIMULATED ORDER
# ==========================================================

@app.route(
    "/simulate_order",
    methods=["POST"]
)
def simulate_order():

    if not is_logged_in():

        return redirect(
            url_for("login")
        )

    customer_id = request.form.get(
        "customer_id"
    )

    if not customer_id:

        return redirect(
            url_for("customer_analysis")
        )

    try:

        customer_id = int(
            customer_id
        )

        policy = get_customer_policy(
            customer_id
        )

        if not policy:

            return {
                "status": "error",
                "message": "Customer not found."
            }

        # Account frozen
        if policy["account_status"] == "Frozen":

            return {
                "status": "blocked",
                "action": "Place Order",
                "message": "Order blocked because the customer account is frozen."
            }

        # Orders disabled
        if policy["orders_enabled"] == 0:

            return {
                "status": "blocked",
                "action": "Place Order",
                "message": "New orders are blocked by the enforcement policy."
            }

        # Verification required
        if policy["verification_required"] == 1:

            return {
                "status": "verification_required",
                "action": "Place Order",
                "message": "Additional verification is required before placing an order."
            }

        # Order allowed
        return {
            "status": "allowed",
            "action": "Place Order",
            "message": "Order allowed. Customer policy permits new orders."
        }

    except Exception as e:

        print("\n================================")
        print("SIMULATED ORDER ERROR")
        print("================================")
        print(e)

        return {
            "status": "error",
            "message": "Unable to process simulated order."
        }


# ==========================================================
# SIMULATED COD
# ==========================================================

@app.route(
    "/simulate_cod",
    methods=["POST"]
)
def simulate_cod():

    if not is_logged_in():

        return redirect(
            url_for("login")
        )

    customer_id = request.form.get(
        "customer_id"
    )

    if not customer_id:

        return redirect(
            url_for("customer_analysis")
        )

    try:

        customer_id = int(
            customer_id
        )

        policy = get_customer_policy(
            customer_id
        )

        if not policy:

            return {
                "status": "error",
                "message": "Customer not found."
            }

        if policy["account_status"] == "Frozen":

            return {
                "status": "blocked",
                "action": "Cash on Delivery",
                "message": "COD blocked because the customer account is frozen."
            }

        if policy["cod_enabled"] == 0:

            return {
                "status": "blocked",
                "action": "Cash on Delivery",
                "message": "Cash on Delivery is disabled by the enforcement policy."
            }

        if policy["verification_required"] == 1:

            return {
                "status": "verification_required",
                "action": "Cash on Delivery",
                "message": "Additional verification is required before using COD."
            }

        return {
            "status": "allowed",
            "action": "Cash on Delivery",
            "message": "COD allowed. Customer policy permits Cash on Delivery."
        }

    except Exception as e:

        print("\n================================")
        print("SIMULATED COD ERROR")
        print("================================")
        print(e)

        return {
            "status": "error",
            "message": "Unable to process simulated COD request."
        }


# ==========================================================
# SIMULATED RETURN
# ==========================================================

@app.route(
    "/simulate_return",
    methods=["POST"]
)
def simulate_return():

    if not is_logged_in():

        return redirect(
            url_for("login")
        )

    customer_id = request.form.get(
        "customer_id"
    )

    if not customer_id:

        return redirect(
            url_for("customer_analysis")
        )

    try:

        customer_id = int(
            customer_id
        )

        policy = get_customer_policy(
            customer_id
        )

        if not policy:

            return {
                "status": "error",
                "message": "Customer not found."
            }

        if policy["account_status"] == "Frozen":

            return {
                "status": "blocked",
                "action": "Return Request",
                "message": "Return request blocked because the customer account is frozen."
            }

        if policy["returns_enabled"] == 0:

            return {
                "status": "blocked",
                "action": "Return Request",
                "message": "Return requests are restricted by the enforcement policy."
            }

        if policy["verification_required"] == 1:

            return {
                "status": "verification_required",
                "action": "Return Request",
                "message": "Additional verification is required before requesting a return."
            }

        return {
            "status": "allowed",
            "action": "Return Request",
            "message": "Return request allowed. Customer policy permits returns."
        }

    except Exception as e:

        print("\n================================")
        print("SIMULATED RETURN ERROR")
        print("================================")
        print(e)

        return {
            "status": "error",
            "message": "Unable to process simulated return request."
        }


# ==========================================================
# SIMULATED HIGH-VALUE PRODUCT
# ==========================================================

@app.route(
    "/simulate_high_value",
    methods=["POST"]
)
def simulate_high_value():

    if not is_logged_in():

        return redirect(
            url_for("login")
        )

    customer_id = request.form.get(
        "customer_id"
    )

    if not customer_id:

        return redirect(
            url_for("customer_analysis")
        )

    try:

        customer_id = int(
            customer_id
        )

        policy = get_customer_policy(
            customer_id
        )

        if not policy:

            return {
                "status": "error",
                "message": "Customer not found."
            }

        if policy["account_status"] == "Frozen":

            return {
                "status": "blocked",
                "action": "High-Value Product",
                "message": "High-value products are blocked because the customer account is frozen."
            }

        if policy["high_value_products_enabled"] == 0:

            return {
                "status": "blocked",
                "action": "High-Value Product",
                "message": "High-value products are hidden by the enforcement policy."
            }

        if policy["verification_required"] == 1:

            return {
                "status": "verification_required",
                "action": "High-Value Product",
                "message": "Additional verification is required before accessing high-value products."
            }

        return {
            "status": "allowed",
            "action": "High-Value Product",
            "message": "High-value product access allowed."
        }

    except Exception as e:

        print("\n================================")
        print("SIMULATED HIGH-VALUE PRODUCT ERROR")
        print("================================")
        print(e)

        return {
            "status": "error",
            "message": "Unable to process high-value product request."
        }


# ==========================================================
# VIEW CURRENT CUSTOMER POLICY
# ==========================================================

@app.route(
    "/customer_policy/<int:customer_id>"
)
def customer_policy(customer_id):

    if not is_logged_in():

        return redirect(
            url_for("login")
        )

    policy = get_customer_policy(
        customer_id
    )

    if not policy:

        return {
            "status": "error",
            "message": "Customer not found."
        }

    return policy

# ==========================================================
# REPORTS
# ==========================================================

@app.route("/reports")
def reports():

    if not is_logged_in():
        return redirect(
            url_for("login")
        )

    # ======================================================
    # GET CURRENTLY SELECTED CUSTOMER
    # ======================================================

    selected_customer_id = session.get(
        "selected_customer_id"
    )

    if not selected_customer_id:
        return redirect(
            url_for("customer_analysis")
        )

    connection = None
    cursor = None

    try:

        connection = get_db_connection()

        cursor = connection.cursor(
            dictionary=True
        )

        # ==================================================
        # GET LATEST ASSESSMENT
        # ==================================================

        cursor.execute(
            """
            SELECT
                ta.assessment_id,
                ta.customer_id,
                ta.assessment_date,

                ta.rbs,
                ta.ais,
                ta.cis,
                ta.res,
                ta.pes,
                ta.cti,

                ta.anomaly_prediction,
                ta.anomaly_score,

                ta.trust_level,
                ta.recommended_action,
                ta.model_version,

                c.customer_name,
                c.email,
                c.phone,
                c.age,
                c.country,
                c.customer_segment,
                c.platform,
                c.device_type

            FROM trust_assessments ta

            INNER JOIN customers c
                ON ta.customer_id = c.customer_id

            WHERE ta.customer_id = %s

            ORDER BY
                ta.assessment_date DESC,
                ta.assessment_id DESC

            LIMIT 1
            """,
            (
                selected_customer_id,
            )
        )

        assessment = cursor.fetchone()

        # ==================================================
        # GET ACTUAL ORDER COUNT
        # ==================================================

        cursor.execute(
            """
            SELECT
                COUNT(*) AS order_count
            FROM orders
            WHERE customer_id = %s
            """,
            (
                selected_customer_id,
            )
        )

        order_result = cursor.fetchone()

        order_count = int(
            order_result["order_count"]
        )

        # ==================================================
        # DEFAULT HISTORY DATA
        # ==================================================

        history = []
        chart_labels = []
        chart_values = []

        # ==================================================
        # ONLY LOAD HISTORY WHEN CUSTOMER HAS MORE THAN
        # ONE ACTUAL ORDER
        # ==================================================

        if order_count > 1:

            cursor.execute(
                """
                SELECT
                    assessment_id,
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
                    model_version

                FROM trust_assessments

                WHERE customer_id = %s

                ORDER BY
                    assessment_date DESC,
                    assessment_id DESC

                LIMIT 12
                """,
                (
                    selected_customer_id,
                )
            )

            history = cursor.fetchall()

            chart_rows = list(history)
            chart_rows.reverse()

            for row in chart_rows:

                if row["assessment_date"]:
                    chart_labels.append(
                        row["assessment_date"].strftime(
                            "%d %b"
                        )
                    )
                else:
                    chart_labels.append("")

                cti_value = row["cti"]

                if cti_value is None:
                    cti_value = 0
                else:
                    cti_value = float(cti_value)
                    if cti_value <= 1:
                        cti_value *= 100

                chart_values.append(
                    round(cti_value, 2)
                )

        # ==================================================
        # SEND DATA TO REPORTS PAGE
        # ==================================================

        return render_template(
            "reports.html",
            assessment=assessment,
            history=history,
            chart_labels=chart_labels,
            chart_values=chart_values,
            order_count=order_count
        )

    except Error as e:

        print("\n================================")
        print("REPORTS DATABASE ERROR")
        print("================================")
        print(e)

        return render_template(
            "reports.html",
            assessment=None,
            history=[],
            chart_labels=[],
            chart_values=[],
            order_count=0,
            error="Unable to load customer report."
        )

    finally:

        if cursor:
            cursor.close()

        if connection:
            connection.close()


# ==========================================================
# ML CONNECTION TEST
# ==========================================================

@app.route("/test_ml")
def test_ml():

    return {
        "status": "success",

        "message": (
            "TrustLens ML pipeline "
            "connected to Flask"
        )
    }


# ==========================================================
# RUN APPLICATION
# ==========================================================

if __name__ == "__main__":

    app.run(
        debug=True
    )