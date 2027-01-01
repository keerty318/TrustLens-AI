-- TrustLens AI: clean database schema (MySQL / TiDB).
-- No real credentials, customer records, account creation or destructive statements.
-- Run on a new database; IF NOT EXISTS does not migrate older tables.
CREATE DATABASE IF NOT EXISTS trustlens_ai CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;
USE trustlens_ai;

CREATE TABLE IF NOT EXISTS customers (
    customer_id INT AUTO_INCREMENT PRIMARY KEY,
    customer_name VARCHAR(100) NOT NULL,
    email VARCHAR(150) UNIQUE,
    phone VARCHAR(20),
    age INT,
    country VARCHAR(100),
    customer_segment VARCHAR(50),
    platform VARCHAR(50),
    device_type VARCHAR(50),
    created_date DATE NOT NULL,
    account_status VARCHAR(20) NOT NULL DEFAULT 'Active',
    orders_enabled TINYINT(1) NOT NULL DEFAULT 1,
    returns_enabled TINYINT(1) NOT NULL DEFAULT 1,
    cod_enabled TINYINT(1) NOT NULL DEFAULT 1,
    high_value_products_enabled TINYINT(1) NOT NULL DEFAULT 1,
    verification_required TINYINT(1) NOT NULL DEFAULT 0
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS orders (
    order_id BIGINT AUTO_INCREMENT PRIMARY KEY,
    customer_id INT NOT NULL,
    order_date DATETIME NOT NULL,
    product_category VARCHAR(100),
    payment_method VARCHAR(50),
    order_amount_usd DECIMAL(10,2),
    is_high_value_item BOOLEAN DEFAULT FALSE,
    discount_used BOOLEAN DEFAULT FALSE,
    shipping_carrier VARCHAR(100),
    wishlist_to_cart_time_hrs DECIMAL(8,2),
    order_status VARCHAR(50),

    CONSTRAINT fk_orders_customer
        FOREIGN KEY (customer_id)
        REFERENCES customers(customer_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS returns (
    return_id BIGINT AUTO_INCREMENT PRIMARY KEY,
    order_id BIGINT NOT NULL,
    return_date DATETIME NOT NULL,
    refund_amount_requested_usd DECIMAL(10,2),
    return_reason VARCHAR(150),
    item_returned_opened BOOLEAN DEFAULT FALSE,
    return_packaging_intact BOOLEAN DEFAULT TRUE,
    photo_evidence_provided BOOLEAN DEFAULT FALSE,
    tracking_number_valid BOOLEAN DEFAULT TRUE,
    review_left_after_return BOOLEAN DEFAULT FALSE,

    CONSTRAINT fk_returns_order
        FOREIGN KEY (order_id)
        REFERENCES orders(order_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS customer_security (
    security_id BIGINT AUTO_INCREMENT PRIMARY KEY,
    customer_id INT NOT NULL,
    multiple_accounts_flag BOOLEAN DEFAULT FALSE,
    refund_to_different_account BOOLEAN DEFAULT FALSE,
    address_change_before_delivery BOOLEAN DEFAULT FALSE,

    CONSTRAINT fk_security_customer
        FOREIGN KEY (customer_id)
        REFERENCES customers(customer_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE,

    CONSTRAINT uq_security_customer
        UNIQUE (customer_id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS customer_interactions (
    interaction_id BIGINT AUTO_INCREMENT PRIMARY KEY,
    customer_id INT NOT NULL,
    previous_dispute_count INT DEFAULT 0,
    customer_support_contacts INT DEFAULT 0,
    interaction_date DATETIME NOT NULL,

    CONSTRAINT fk_interactions_customer
        FOREIGN KEY (customer_id)
        REFERENCES customers(customer_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS trust_assessments (
    assessment_id BIGINT AUTO_INCREMENT PRIMARY KEY,
    customer_id INT NOT NULL,
    assessment_date DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,

    rbs DECIMAL(6,4),
    ais DECIMAL(6,4),
    cis DECIMAL(6,4),
    res DECIMAL(6,4),
    pes DECIMAL(6,4),
    cti DECIMAL(6,4),

    anomaly_prediction VARCHAR(20),
    anomaly_score DECIMAL(10,6),

    trust_level VARCHAR(20),
    recommended_action TEXT,

    model_version VARCHAR(20),

    CONSTRAINT fk_assessments_customer
        FOREIGN KEY (customer_id)
        REFERENCES customers(customer_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE
) ENGINE=InnoDB;

-- Minimal admin table inferred from app.py login/register queries.
-- No preset admin accounts. Register through the application.
CREATE TABLE IF NOT EXISTS admin_users (
    admin_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(190) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL
 ) ENGINE=InnoDB;
