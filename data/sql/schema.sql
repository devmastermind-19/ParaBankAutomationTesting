-- ============================================================================
-- ParaBank Automation Framework - MySQL Schema (XAMPP & GitHub Actions CI)
-- ============================================================================

CREATE DATABASE IF NOT EXISTS parabank_automation_db
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE parabank_automation_db;

CREATE TABLE IF NOT EXISTS registration_cases (
    test_case_id VARCHAR(20) PRIMARY KEY,
    test_case_description VARCHAR(255) NOT NULL,
    expected_result VARCHAR(20) NOT NULL,
    bug_id VARCHAR(50) NOT NULL DEFAULT '',
    first_name VARCHAR(100) NOT NULL DEFAULT '',
    last_name VARCHAR(100) NOT NULL DEFAULT '',
    address VARCHAR(255) NOT NULL DEFAULT '',
    city VARCHAR(100) NOT NULL DEFAULT '',
    state VARCHAR(100) NOT NULL DEFAULT '',
    zip_code VARCHAR(30) NOT NULL DEFAULT '',
    phone VARCHAR(30) NOT NULL DEFAULT '',
    ssn VARCHAR(30) NOT NULL DEFAULT '',
    username VARCHAR(100) NOT NULL DEFAULT '',
    password VARCHAR(100) NOT NULL DEFAULT '',
    confirm_password VARCHAR(100) NOT NULL DEFAULT '',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS bill_pay_cases (
    test_case_id VARCHAR(20) PRIMARY KEY,
    test_case_description VARCHAR(255) NOT NULL,
    expected_result VARCHAR(20) NOT NULL,
    bug_id VARCHAR(50) NOT NULL DEFAULT '',
    payee_name VARCHAR(100) NOT NULL DEFAULT '',
    address VARCHAR(255) NOT NULL DEFAULT '',
    city VARCHAR(100) NOT NULL DEFAULT '',
    state VARCHAR(100) NOT NULL DEFAULT '',
    zip_code VARCHAR(30) NOT NULL DEFAULT '',
    phone_number VARCHAR(30) NOT NULL DEFAULT '',
    account_number VARCHAR(50) NOT NULL DEFAULT '',
    verify_account_number VARCHAR(50) NOT NULL DEFAULT '',
    amount VARCHAR(30) NOT NULL DEFAULT '',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS update_profile_cases (
    test_case_id VARCHAR(20) PRIMARY KEY,
    test_case_description VARCHAR(255) NOT NULL,
    expected_result VARCHAR(20) NOT NULL,
    bug_id VARCHAR(50) NOT NULL DEFAULT '',
    first_name VARCHAR(100) NOT NULL DEFAULT '',
    last_name VARCHAR(100) NOT NULL DEFAULT '',
    address VARCHAR(255) NOT NULL DEFAULT '',
    city VARCHAR(100) NOT NULL DEFAULT '',
    state VARCHAR(100) NOT NULL DEFAULT '',
    zip_code VARCHAR(30) NOT NULL DEFAULT '',
    phone VARCHAR(30) NOT NULL DEFAULT '',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS forgot_login_cases (
    test_case_id VARCHAR(20) PRIMARY KEY,
    test_case_description VARCHAR(255) NOT NULL,
    expected_result VARCHAR(20) NOT NULL,
    bug_id VARCHAR(50) NOT NULL DEFAULT '',
    first_name VARCHAR(100) NOT NULL DEFAULT '',
    last_name VARCHAR(100) NOT NULL DEFAULT '',
    address VARCHAR(255) NOT NULL DEFAULT '',
    city VARCHAR(100) NOT NULL DEFAULT '',
    state VARCHAR(100) NOT NULL DEFAULT '',
    zip_code VARCHAR(30) NOT NULL DEFAULT '',
    ssn VARCHAR(30) NOT NULL DEFAULT '',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS customer_care_cases (
    test_case_id VARCHAR(20) PRIMARY KEY,
    test_case_description VARCHAR(255) NOT NULL,
    expected_result VARCHAR(20) NOT NULL,
    bug_id VARCHAR(50) NOT NULL DEFAULT '',
    name VARCHAR(100) NOT NULL DEFAULT '',
    email VARCHAR(150) NOT NULL DEFAULT '',
    phone VARCHAR(30) NOT NULL DEFAULT '',
    message TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
