-- TrustLens AI: fictional demo records, adapted from the supplied example SQL.
-- Run ONCE after schema.sql, on an EMPTY demo database only.
-- Explicit IDs preserve relationships and cause conflicts rather than overwriting existing rows.
-- No real personal details, admin accounts, password hashes or trust assessment results.
USE trustlens_ai;
START TRANSACTION;

INSERT INTO customers
(customer_id, customer_name, email, phone, age, country, customer_segment, platform, device_type, created_date)
VALUES
(1, 'Demo Customer 01', 'demo01@example.com', NULL, 28, 'India', 'Regular', 'Web', 'Desktop', '2023-01-15'),
(2, 'Demo Customer 02', 'demo02@example.com', NULL, 32, 'India', 'Premium', 'Mobile', 'Android', '2022-06-10'),
(3, 'Demo Customer 03', 'demo03@example.com', NULL, 25, 'India', 'Regular', 'Web', 'Desktop', '2024-02-20'),
(4, 'Demo Customer 04', 'demo04@example.com', NULL, 35, 'India', 'Premium', 'Mobile', 'iOS', '2021-09-05'),
(5, 'Demo Customer 05', 'demo05@example.com', NULL, 29, 'India', 'Regular', 'Web', 'Android', '2023-05-12'),
(6, 'Demo Customer 06', 'demo06@example.com', NULL, 27, 'India', 'Regular', 'Mobile', 'Android', '2024-01-08'),
(7, 'Demo Customer 07', 'demo07@example.com', NULL, 41, 'India', 'Premium', 'Web', 'Desktop', '2020-11-18'),
(8, 'Demo Customer 08', 'demo08@example.com', NULL, 30, 'India', 'Regular', 'Mobile', 'iOS', '2023-08-22'),
(9, 'Demo Customer 09', 'demo09@example.com', NULL, 38, 'India', 'Regular', 'Web', 'Desktop', '2022-03-14'),
(10, 'Demo Customer 10', 'demo10@example.com', NULL, 24, 'India', 'New', 'Mobile', 'Android', '2025-01-10');

INSERT INTO orders
(order_id, customer_id, order_date, product_category, payment_method,
 order_amount_usd, is_high_value_item, discount_used,
 shipping_carrier, wishlist_to_cart_time_hrs, order_status)
VALUES
(1, 1, '2026-01-10 10:30:00', 'Electronics', 'Credit Card', 450.00, TRUE, FALSE, 'DHL', 12.5, 'Delivered'),
(2, 1, '2026-02-15 14:20:00', 'Books', 'UPI', 35.00, FALSE, TRUE, 'FedEx', 5.0, 'Delivered'),
(3, 1, '2026-03-20 09:15:00', 'Clothing', 'Credit Card', 80.00, FALSE, FALSE, 'DHL', 8.0, 'Delivered'),
(4, 1, '2026-05-05 16:40:00', 'Electronics', 'UPI', 600.00, TRUE, FALSE, 'FedEx', 18.0, 'Delivered'),
(5, 2, '2025-11-12 11:00:00', 'Beauty', 'Credit Card', 120.00, FALSE, TRUE, 'DHL', 6.0, 'Delivered'),
(6, 2, '2026-01-18 13:30:00', 'Electronics', 'UPI', 750.00, TRUE, FALSE, 'FedEx', 20.0, 'Delivered'),
(7, 2, '2026-03-11 10:10:00', 'Clothing', 'Credit Card', 150.00, FALSE, TRUE, 'DHL', 7.5, 'Delivered'),
(8, 2, '2026-05-22 15:20:00', 'Books', 'UPI', 45.00, FALSE, FALSE, 'FedEx', 4.5, 'Delivered'),
(9, 3, '2026-01-05 09:00:00', 'Electronics', 'COD', 500.00, TRUE, TRUE, 'DHL', 3.0, 'Delivered'),
(10, 3, '2026-01-25 12:00:00', 'Clothing', 'COD', 180.00, FALSE, TRUE, 'FedEx', 2.5, 'Delivered'),
(11, 3, '2026-02-14 17:30:00', 'Shoes', 'COD', 220.00, FALSE, TRUE, 'DHL', 1.5, 'Delivered'),
(12, 3, '2026-03-02 11:45:00', 'Electronics', 'COD', 650.00, TRUE, TRUE, 'FedEx', 2.0, 'Delivered'),
(13, 4, '2025-10-10 10:00:00', 'Electronics', 'Credit Card', 1200.00, TRUE, FALSE, 'DHL', 25.0, 'Delivered'),
(14, 4, '2025-12-15 14:00:00', 'Beauty', 'Credit Card', 250.00, FALSE, TRUE, 'FedEx', 10.0, 'Delivered'),
(15, 4, '2026-02-20 09:30:00', 'Electronics', 'UPI', 900.00, TRUE, FALSE, 'DHL', 22.0, 'Delivered'),
(16, 4, '2026-05-10 16:00:00', 'Clothing', 'Credit Card', 180.00, FALSE, FALSE, 'FedEx', 12.0, 'Delivered'),
(17, 5, '2026-01-12 10:15:00', 'Books', 'UPI', 60.00, FALSE, TRUE, 'DHL', 5.0, 'Delivered'),
(18, 5, '2026-02-10 13:45:00', 'Electronics', 'Credit Card', 400.00, TRUE, FALSE, 'FedEx', 15.0, 'Delivered'),
(19, 5, '2026-04-08 11:20:00', 'Shoes', 'UPI', 140.00, FALSE, TRUE, 'DHL', 6.5, 'Delivered'),
(20, 5, '2026-06-01 17:00:00', 'Clothing', 'Credit Card', 90.00, FALSE, FALSE, 'FedEx', 9.0, 'Delivered'),
(21, 6, '2026-01-08 09:30:00', 'Electronics', 'COD', 800.00, TRUE, TRUE, 'DHL', 2.0, 'Delivered'),
(22, 6, '2026-01-20 10:30:00', 'Electronics', 'COD', 950.00, TRUE, TRUE, 'FedEx', 1.5, 'Delivered'),
(23, 6, '2026-02-05 15:00:00', 'Clothing', 'COD', 300.00, FALSE, TRUE, 'DHL', 2.5, 'Delivered'),
(24, 6, '2026-03-15 12:30:00', 'Electronics', 'COD', 1100.00, TRUE, TRUE, 'FedEx', 1.0, 'Delivered'),
(25, 7, '2025-08-15 10:00:00', 'Books', 'Credit Card', 40.00, FALSE, FALSE, 'DHL', 10.0, 'Delivered'),
(26, 7, '2025-10-20 13:00:00', 'Electronics', 'Credit Card', 550.00, TRUE, FALSE, 'FedEx', 20.0, 'Delivered'),
(27, 7, '2026-01-15 11:30:00', 'Clothing', 'UPI', 100.00, FALSE, TRUE, 'DHL', 8.0, 'Delivered'),
(28, 7, '2026-04-25 16:30:00', 'Electronics', 'Credit Card', 700.00, TRUE, FALSE, 'FedEx', 18.0, 'Delivered'),
(29, 8, '2026-01-20 10:30:00', 'Beauty', 'UPI', 90.00, FALSE, TRUE, 'DHL', 7.0, 'Delivered'),
(30, 8, '2026-02-18 12:00:00', 'Clothing', 'Credit Card', 130.00, FALSE, FALSE, 'FedEx', 11.0, 'Delivered'),
(31, 8, '2026-04-12 14:30:00', 'Shoes', 'UPI', 180.00, FALSE, TRUE, 'DHL', 6.0, 'Delivered'),
(32, 8, '2026-06-10 09:45:00', 'Books', 'Credit Card', 50.00, FALSE, FALSE, 'FedEx', 5.5, 'Delivered'),
(33, 9, '2026-01-03 08:30:00', 'Electronics', 'COD', 1000.00, TRUE, TRUE, 'DHL', 1.0, 'Delivered'),
(34, 9, '2026-01-10 09:00:00', 'Electronics', 'COD', 1200.00, TRUE, TRUE, 'FedEx', 0.8, 'Delivered'),
(35, 9, '2026-01-18 10:00:00', 'Electronics', 'COD', 900.00, TRUE, TRUE, 'DHL', 1.2, 'Delivered'),
(36, 9, '2026-02-01 11:00:00', 'Shoes', 'COD', 350.00, FALSE, TRUE, 'FedEx', 1.5, 'Delivered'),
(37, 10, '2026-08-01 10:00:00', 'Books', 'UPI', 30.00, FALSE, FALSE, 'DHL', 6.0, 'Delivered'),
(38, 10, '2026-08-15 14:00:00', 'Clothing', 'UPI', 70.00, FALSE, TRUE, 'FedEx', 8.0, 'Delivered');

INSERT INTO returns
(return_id, 
    order_id,
    return_date,
    refund_amount_requested_usd,
    return_reason,
    item_returned_opened,
    return_packaging_intact,
    photo_evidence_provided,
    tracking_number_valid,
    review_left_after_return
)
VALUES
(1, 2, '2026-02-20 10:00:00', 35.00, 'Changed Mind',
 FALSE, TRUE, TRUE, TRUE, TRUE),
(2, 7, '2026-03-18 11:30:00', 150.00, 'Size Issue',
 FALSE, TRUE, TRUE, TRUE, TRUE),
(3, 9,  '2026-01-15 10:00:00', 500.00, 'Not as Expected',
 TRUE, FALSE, FALSE, TRUE, FALSE),
(4, 10, '2026-02-01 12:00:00', 180.00, 'Changed Mind',
 TRUE, FALSE, FALSE, TRUE, FALSE),
(5, 11, '2026-02-20 15:00:00', 220.00, 'Product Issue',
 TRUE, FALSE, TRUE, FALSE, FALSE),
(6, 14, '2025-12-22 10:30:00', 250.00, 'Size Issue',
 FALSE, TRUE, TRUE, TRUE, TRUE),
(7, 19, '2026-04-15 10:00:00', 140.00, 'Changed Mind',
 FALSE, TRUE, TRUE, TRUE, TRUE),
(8, 21, '2026-01-15 09:00:00', 800.00, 'Not as Expected',
 TRUE, FALSE, FALSE, FALSE, FALSE),
(9, 22, '2026-01-28 11:00:00', 950.00, 'Product Issue',
 TRUE, FALSE, FALSE, FALSE, FALSE),
(10, 24, '2026-03-25 14:00:00', 1100.00, 'Changed Mind',
 TRUE, FALSE, FALSE, FALSE, FALSE),
(11, 31, '2026-04-20 10:00:00', 180.00, 'Size Issue',
 FALSE, TRUE, TRUE, TRUE, TRUE),
(12, 33, '2026-01-08 10:00:00', 1000.00, 'Not as Expected',
 TRUE, FALSE, FALSE, FALSE, FALSE),
(13, 34, '2026-01-15 11:00:00', 1200.00, 'Product Issue',
 TRUE, FALSE, FALSE, FALSE, FALSE),
(14, 35, '2026-01-25 13:00:00', 900.00, 'Changed Mind',
 TRUE, FALSE, FALSE, FALSE, FALSE),
(15, 36, '2026-02-10 14:00:00', 350.00, 'Not as Expected',
 TRUE, FALSE, FALSE, FALSE, FALSE),
(16, 38, '2026-08-20 10:00:00', 70.00, 'Size Issue',
 FALSE, TRUE, TRUE, TRUE, TRUE);

INSERT INTO customer_security
(security_id, 
    customer_id,
    multiple_accounts_flag,
    refund_to_different_account,
    address_change_before_delivery
)
VALUES
(1, 1, FALSE, FALSE, FALSE),
(2, 2, FALSE, FALSE, FALSE),
(3, 3, TRUE, FALSE, TRUE),
(4, 4, FALSE, FALSE, FALSE),
(5, 5, FALSE, FALSE, FALSE),
(6, 6, TRUE, TRUE, TRUE),
(7, 7, FALSE, FALSE, FALSE),
(8, 8, FALSE, FALSE, FALSE),
(9, 9, TRUE, TRUE, TRUE),
(10, 10, FALSE, FALSE, FALSE);

INSERT INTO customer_interactions
(interaction_id, 
    customer_id,
    previous_dispute_count,
    customer_support_contacts,
    interaction_date
)
VALUES
(1, 1, 0, 1, '2026-05-06 10:00:00'),
(2, 2, 0, 2, '2026-05-23 11:30:00'),
(3, 3, 2, 5, '2026-03-03 14:00:00'),
(4, 4, 0, 1, '2026-05-11 09:30:00'),
(5, 5, 1, 3, '2026-06-02 15:00:00'),
(6, 6, 3, 7, '2026-03-26 16:30:00'),
(7, 7, 0, 0, '2026-04-26 10:30:00'),
(8, 8, 0, 2, '2026-06-11 11:00:00'),
(9, 9, 5, 10, '2026-02-11 13:30:00'),
(10, 10, 0, 1, '2026-08-21 10:00:00');

COMMIT;
