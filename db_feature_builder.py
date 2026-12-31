from datetime import datetime
from dbconnector import get_db_connection


def get_connection():
    return get_db_connection()


# ============================================================
# VALUE MAPPING
# ============================================================

def map_customer_segment(value):

    mapping = {
        "Regular": "Silver",
        "Premium": "Gold"
    }

    return mapping.get(value, value)


def map_country(value):

    mapping = {
        "India": "IN",
        "USA": "US",
        "United States": "US",
        "Canada": "CA",
        "UK": "GB",
        "Germany": "DE",
        "France": "FR",
        "Australia": "AU",
        "Brazil": "BR"
    }

    return mapping.get(value, value)


def map_platform(value):

    mapping = {
        "Web": "Web Browser",
        "Mobile": "Mobile App",
        "Tablet": "Tablet App"
    }

    return mapping.get(value, value)


def map_device(value):

    mapping = {
        "Desktop": "Windows PC",
        "Windows": "Windows PC",
        "iOS": "iPhone",
        "Android": "Android",
        "Mac": "MacBook",
        "Tablet": "iPad"
    }

    return mapping.get(value, value)


def map_payment_method(value):

    mapping = {
        "UPI": "Credit Card",
        "COD": "Debit Card"
    }

    return mapping.get(value, value)


def map_return_reason(value):

    mapping = {
        "Size Issue": "Too Small",
        "Product Issue": "Quality Issue",
        "Not as Expected": "Not As Described"
    }

    return mapping.get(value, value)


# ============================================================
# GET CUSTOMER DATA
# ============================================================

def get_customer_data(customer_id):

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    try:

        # =====================================================
        # CUSTOMER
        # =====================================================

        cursor.execute(
            """
            SELECT
                customer_id,
                age,
                country,
                customer_segment,
                platform,
                device_type,
                created_date
            FROM customers
            WHERE customer_id = %s
            """,
            (customer_id,)
        )

        customer = cursor.fetchone()

        if customer is None:
            raise ValueError(
                f"Customer {customer_id} not found."
            )


        # =====================================================
        # ORDERS
        # =====================================================

        cursor.execute(
            """
            SELECT
                order_id,
                customer_id,
                order_date,
                product_category,
                payment_method,
                order_amount_usd,
                is_high_value_item,
                discount_used,
                shipping_carrier,
                wishlist_to_cart_time_hrs,
                order_status
            FROM orders
            WHERE customer_id = %s
            ORDER BY order_date DESC
            """,
            (customer_id,)
        )

        orders = cursor.fetchall()

        if len(orders) == 0:
            raise ValueError(
                f"No orders found for customer {customer_id}."
            )


        # =====================================================
        # ORDER STATISTICS
        # =====================================================

        total_orders = len(orders)

        total_order_value = sum(
            float(order["order_amount_usd"] or 0)
            for order in orders
        )

        avg_order_value = (
            total_order_value / total_orders
            if total_orders > 0
            else 0
        )


        # =====================================================
        # RETURNS
        # =====================================================

        cursor.execute(
            """
            SELECT
                r.return_id,
                r.order_id,
                r.return_date,
                r.refund_amount_requested_usd,
                r.return_reason,
                r.item_returned_opened,
                r.return_packaging_intact,
                r.photo_evidence_provided,
                r.tracking_number_valid,
                r.review_left_after_return,
                o.order_date
            FROM returns r
            JOIN orders o
                ON r.order_id = o.order_id
            WHERE o.customer_id = %s
            ORDER BY r.return_date DESC
            """,
            (customer_id,)
        )

        returns = cursor.fetchall()


        # =====================================================
        # RETURN STATISTICS
        # =====================================================

        total_returns = len(returns)

        if total_orders > 0:

            return_rate_pct = (
                total_returns / total_orders
            ) * 100

        else:

            return_rate_pct = 0


        # =====================================================
        # LATEST RETURN
        # =====================================================

        if len(returns) > 0:

            latest_return = returns[0]

            refund_amount = float(
                latest_return[
                    "refund_amount_requested_usd"
                ] or 0
            )

            return_reason = (
                latest_return["return_reason"]
                or "Changed Mind"
            )

            item_returned_opened = int(
                latest_return[
                    "item_returned_opened"
                ] or 0
            )

            return_packaging_intact = int(
                latest_return[
                    "return_packaging_intact"
                ] or 0
            )

            photo_evidence_provided = int(
                latest_return[
                    "photo_evidence_provided"
                ] or 0
            )

            tracking_number_valid = int(
                latest_return[
                    "tracking_number_valid"
                ] or 0
            )

            review_left_after_return = int(
                latest_return[
                    "review_left_after_return"
                ] or 0
            )

            order_date_for_return = (
                latest_return["order_date"]
            )

            return_date_for_return = (
                latest_return["return_date"]
            )

            if (
                order_date_for_return
                and return_date_for_return
            ):

                days_to_return = (
                    return_date_for_return
                    - order_date_for_return
                ).days

            else:

                days_to_return = 0

        else:

            latest_return = {
                "return_date": None
            }

            refund_amount = 0

            return_reason = "Changed Mind"

            item_returned_opened = 0

            return_packaging_intact = 1

            photo_evidence_provided = 0

            tracking_number_valid = 1

            review_left_after_return = 0


            days_to_return = 0


        # =====================================================
        # SECURITY
        # =====================================================

        cursor.execute(
            """
            SELECT
                multiple_accounts_flag,
                refund_to_different_account,
                address_change_before_delivery
            FROM customer_security
            WHERE customer_id = %s
            """,
            (customer_id,)
        )

        security = cursor.fetchone()

        if security is None:

            security = {
                "multiple_accounts_flag": 0,
                "refund_to_different_account": 0,
                "address_change_before_delivery": 0
            }


        # =====================================================
        # CUSTOMER INTERACTIONS
        # =====================================================

        cursor.execute(
            """
            SELECT
                previous_dispute_count,
                customer_support_contacts,
                interaction_date
            FROM customer_interactions
            WHERE customer_id = %s
            ORDER BY interaction_date DESC
            LIMIT 1
            """,
            (customer_id,)
        )

        interaction = cursor.fetchone()

        if interaction is None:

            interaction = {
                "previous_dispute_count": 0,
                "customer_support_contacts": 0
            }


        # =====================================================
        # LATEST ORDER / RETURN-ORDER ALIGNMENT
        # =====================================================
        #
        # If a return exists:
        #
        #     latest return
        #          ↓
        #     return.order_id
        #          ↓
        #     exact matching order
        #
        # This ensures that order-level and return-level
        # features belong to the same transaction.
        #
        # If there is no return, the latest order is used.
        # =====================================================

        if len(returns) > 0:

            latest_return = returns[0]

            order_by_id = {
                order["order_id"]: order
                for order in orders
            }

            latest_order = order_by_id.get(
                latest_return["order_id"]
            )

            if latest_order is None:

                raise ValueError(
                    f"Order {latest_return['order_id']} linked to "
                    f"the latest return was not found for customer "
                    f"{customer_id}."
                )

        else:

            latest_order = orders[0]


        # =====================================================
        # ALIGNED ORDER / RETURN DATES
        # =====================================================

        order_date = latest_order["order_date"]

        return_date = (
            latest_return["return_date"]
            if len(returns) > 0
            else None
        )


        # =====================================================
        # ACCOUNT AGE
        # =====================================================

        account_created_date = (
            customer["created_date"]
        )

        assessment_date = datetime.now().date()

        if account_created_date:

            account_age_days = (
                assessment_date
                - account_created_date
            ).days

        else:

            account_age_days = 0


        # =====================================================
        # ORDER DATE FEATURES
        # =====================================================

        if order_date:

            order_year = order_date.year
            order_month = order_date.month
            order_day = order_date.day

        else:

            order_year = 0
            order_month = 0
            order_day = 0


        # =====================================================
        # RETURN DATE FEATURES
        # =====================================================

        if return_date:

            return_year = return_date.year
            return_month = return_date.month
            return_day = return_date.day

        else:

            return_year = 0
            return_month = 0
            return_day = 0


        # =====================================================
        # MODEL INPUT
        # =====================================================

        model_input = {

            # -------------------------------------------------
            # CUSTOMER INFORMATION
            # -------------------------------------------------

            "customer_id":
                customer_id,

            "age":
                int(customer["age"] or 0),

            "account_created_date":
                account_created_date,

            "account_age_days":
                account_age_days,

            "customer_segment":
                map_customer_segment(
                    customer["customer_segment"]
                ),

            "country":
                map_country(
                    customer["country"]
                ),

            "platform":
                map_platform(
                    customer["platform"]
                ),

            "device_type":
                map_device(
                    customer["device_type"]
                ),


            # -------------------------------------------------
            # ORDER INFORMATION
            # -------------------------------------------------

            "order_id":
                latest_order["order_id"],

            "order_date":
                order_date,

            "product_category":
                latest_order[
                    "product_category"
                ],

            "payment_method":
                map_payment_method(
                    latest_order["payment_method"]
                ),

            "avg_order_value_usd":
                avg_order_value,

            "refund_amount_requested_usd":
                refund_amount,

            "is_high_value_item":
                int(
                    latest_order[
                        "is_high_value_item"
                    ] or 0
                ),

            "days_to_return":
                days_to_return,

            "return_reason":
                map_return_reason(
                    return_reason
                ),

            "total_orders_lifetime":
                total_orders,

            "total_returns_lifetime":
                total_returns,

            "return_packaging_intact":
                return_packaging_intact,

            "shipping_carrier":
                latest_order[
                    "shipping_carrier"
                ],

            "wishlist_to_cart_time_hrs":
                float(
                    latest_order[
                        "wishlist_to_cart_time_hrs"
                    ] or 0
                ),

            "discount_used":
                int(
                    latest_order[
                        "discount_used"
                    ] or 0
                ),


            # -------------------------------------------------
            # RETURN INFORMATION
            # -------------------------------------------------

            "return_date":
                return_date,

            "item_returned_opened":
                item_returned_opened,

            "photo_evidence_provided":
                photo_evidence_provided,

            "tracking_number_valid":
                tracking_number_valid,

            "review_left_after_return":
                review_left_after_return,


            # -------------------------------------------------
            # DATE FEATURES
            # -------------------------------------------------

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


            # -------------------------------------------------
            # RETURN FEATURES
            # -------------------------------------------------

            "return_rate_pct":
                return_rate_pct,


            # -------------------------------------------------
            # SECURITY FEATURES
            # -------------------------------------------------

            "multiple_accounts_flag":
                int(
                    security[
                        "multiple_accounts_flag"
                    ] or 0
                ),

            "refund_to_different_account":
                int(
                    security[
                        "refund_to_different_account"
                    ] or 0
                ),

            "address_change_before_delivery":
                int(
                    security[
                        "address_change_before_delivery"
                    ] or 0
                ),


            # -------------------------------------------------
            # INTERACTION FEATURES
            # -------------------------------------------------

            "previous_dispute_count":
                int(
                    interaction[
                        "previous_dispute_count"
                    ] or 0
                ),

            "customer_support_contacts":
                int(
                    interaction[
                        "customer_support_contacts"
                    ] or 0
                )
        }


        return model_input


    finally:

        cursor.close()
        conn.close()


# ============================================================
# DIRECT TEST
# ============================================================

if __name__ == "__main__":

    customer_id = 1

    print(
        f"Fetching customer {customer_id}..."
    )

    data = get_customer_data(
        customer_id
    )

    print(
        "Customer data loaded successfully."
    )

    print("\nCustomer Data:")

    for key, value in data.items():

        print(
            f"{key}: {value}"
        )