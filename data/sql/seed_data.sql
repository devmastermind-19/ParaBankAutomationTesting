-- ============================================================================
-- ParaBank Automation Framework - Initial Seed Data
-- ============================================================================

USE parabank_automation_db;

INSERT INTO registration_cases (
    test_case_id, test_case_description, expected_result, bug_id,
    first_name, last_name, address, city, state, zip_code, phone, ssn,
    username, password, confirm_password
) VALUES
    ('TC_01_001', 'Valid Registration - All fields filled with valid data', 'PASS', '', 'Mubashra', 'Afzal', 'ABC Street', 'Toba Tek Singh', 'Punjab', '54000', '03146241486', '123456789', 'mubashra123', 'Pass@123', 'Pass@123'),
    ('TC_01_002', 'Empty Required Fields - Missing First Name, Last Name, State, Zip Code, Password, Confirm Password', 'PASS', '', '', '', 'Street No. 3, Awami Colony Yaqoob Street', 'Toba Tek Singh', '', '', '03146241486', '123456778', 'mubashra123', '', ''),
    ('TC_01_003', 'Numeric First and Last Name - Application should reject but accepts (BUG_REG_01)', 'FAIL', 'BUG_REG_01', '11', '11', 'ABC Street', 'Toba Tek Singh', 'Paistan', '36071', '03146241486', '123', '11', '11', '11'),
    ('TC_01_004', 'All Numeric Values - Application should reject but accepts (BUG_REG_02)', 'FAIL', 'BUG_REG_02', '11', '11', '11', '11', '11', '11', '11', '11', '11', '11', '11'),
    ('TC_01_005', 'All Special Characters - Application should reject but accepts (BUG_REG_03)', 'FAIL', 'BUG_REG_03', '!', '!', '!', '!', '!', '!', '!', '!', '!', '!', '!')
ON DUPLICATE KEY UPDATE
    test_case_description = VALUES(test_case_description),
    expected_result = VALUES(expected_result),
    bug_id = VALUES(bug_id),
    first_name = VALUES(first_name),
    last_name = VALUES(last_name),
    address = VALUES(address),
    city = VALUES(city),
    state = VALUES(state),
    zip_code = VALUES(zip_code),
    phone = VALUES(phone),
    ssn = VALUES(ssn),
    username = VALUES(username),
    password = VALUES(password),
    confirm_password = VALUES(confirm_password);

INSERT INTO bill_pay_cases (
    test_case_id, test_case_description, expected_result, bug_id,
    payee_name, address, city, state, zip_code, phone_number,
    account_number, verify_account_number, amount
) VALUES
    ('TC_06_001', 'Valid Bill Payment - Payee enters valid information and the payment is processed successfully.', 'PASS', '', 'Mubashra', 'Street No. 3, Awami Colony Yaqoob Street', 'Toba Tek Singh', 'Punjab', '36071', '03146241486', '1232', '1232', '100'),
    ('TC_06_002', 'Numeric values are entered in text fields and the payment should be rejected.', 'FAIL', 'BUG_BP_001', '11', '11', '11', '11', '36071', '03146241486', '1232', '1232', '11'),
    ('TC_06_003', 'Empty mandatory fields - all validation messages should be shown and payment should not be processed.', 'PASS', '', '', '', '', '', '', '', '', '', ''),
    ('TC_06_004', 'Account number mismatch - payment should be rejected and mismatch validation message should be shown.', 'PASS', '', 'Mubashra', 'Street No. 3, Awami Colony Yaqoob Street', 'Toba Tek Singh', 'Punjab', '36071', '03146241486', '1232', '1233', '100')
ON DUPLICATE KEY UPDATE
    test_case_description = VALUES(test_case_description),
    expected_result = VALUES(expected_result),
    bug_id = VALUES(bug_id),
    payee_name = VALUES(payee_name),
    address = VALUES(address),
    city = VALUES(city),
    state = VALUES(state),
    zip_code = VALUES(zip_code),
    phone_number = VALUES(phone_number),
    account_number = VALUES(account_number),
    verify_account_number = VALUES(verify_account_number),
    amount = VALUES(amount);

INSERT INTO update_profile_cases (
    test_case_id, test_case_description, expected_result, bug_id,
    first_name, last_name, address, city, state, zip_code, phone
) VALUES
    ('TC_08_001', 'Valid Update - Profile information is updated successfully.', 'PASS', '', 'Mubashra', 'Afzal', 'Street No. 5, Lahore', 'Lahore', 'Punjab', '54000', '03146241486'),
    ('TC_08_002', 'Required Field Validation - First Name left empty should block update.', 'PASS', '', '', 'Afzal', 'Street No. 5, Lahore', 'Lahore', 'Punjab', '54000', '03146241486'),
    ('TC_08_003', 'Numbers in First and Last Name should be rejected.', 'FAIL', 'BUG_UP_001', '123', '456', 'Street No. 5, Lahore', 'Lahore', 'Punjab', '54000', '03146241486'),
    ('TC_08_004', 'Special Characters in First and Last Name should be rejected.', 'FAIL', 'BUG_UP_002', '@@@', '###', 'Street No. 5, Lahore', 'Lahore', 'Punjab', '54000', '03146241486'),
    ('TC_08_005', 'Special Characters in Zip Code should be rejected.', 'FAIL', 'BUG_UP_003', 'Mubashra', 'Afzal', 'Street No. 5, Lahore', 'Lahore', 'Punjab', '@#$%', '03146241486'),
    ('TC_08_006', 'Special Characters in Phone Number should be rejected.', 'FAIL', 'BUG_UP_004', 'Mubashra', 'Afzal', 'Street No. 5, Lahore', 'Lahore', 'Punjab', '54000', '@#*%&')
ON DUPLICATE KEY UPDATE
    test_case_description = VALUES(test_case_description),
    expected_result = VALUES(expected_result),
    bug_id = VALUES(bug_id),
    first_name = VALUES(first_name),
    last_name = VALUES(last_name),
    address = VALUES(address),
    city = VALUES(city),
    state = VALUES(state),
    zip_code = VALUES(zip_code),
    phone = VALUES(phone);

INSERT INTO forgot_login_cases (
    test_case_id, test_case_description, expected_result, bug_id,
    first_name, last_name, address, city, state, zip_code, ssn
) VALUES
    ('TC_10_001', 'Valid Customer Information - Customer Lookup should return login credentials', 'PASS', '', '', '', '', '', '', '', ''),
    ('TC_10_002', 'Invalid Customer Information - Customer Lookup should show an error message', 'PASS', '', 'WrongName', 'WrongLast', 'ABC Street', 'Lahore', 'Punjab', '11111', '999999999'),
    ('TC_10_003', 'Leave All Fields Empty - Customer Lookup should show required-field validation messages', 'PASS', '', '', '', '', '', '', '', '')
ON DUPLICATE KEY UPDATE
    test_case_description = VALUES(test_case_description),
    expected_result = VALUES(expected_result),
    bug_id = VALUES(bug_id),
    first_name = VALUES(first_name),
    last_name = VALUES(last_name),
    address = VALUES(address),
    city = VALUES(city),
    state = VALUES(state),
    zip_code = VALUES(zip_code),
    ssn = VALUES(ssn);

INSERT INTO customer_care_cases (
    test_case_id, test_case_description, expected_result, bug_id,
    name, email, phone, message
) VALUES
    ('TC_11_001', 'Valid Customer Care Request - Request should be submitted successfully', 'PASS', '', 'Mubashra Afzal', 'mubashra.afzal@gmail.com', '03146241486', 'I need help regarding my account.'),
    ('TC_11_002', 'Required Fields Validation - All fields empty should show validation messages', 'PASS', '', '', '', '', ''),
    ('TC_11_003', 'Numeric Name Validation - Numeric name should be rejected', 'FAIL', 'BUG_CC_001', '12345', 'mubashra.afzal@gmail.com', '03146241486', 'Testing numeric name.'),
    ('TC_11_004', 'Special Characters in Name Validation - Name with special characters should be rejected', 'FAIL', 'BUG_CC_002', '@#$%^', 'mubashra.afzal@gmail.com', '03146241486', 'Testing special characters.'),
    ('TC_11_005', 'Invalid Email Validation - Invalid email should be rejected', 'FAIL', 'BUG_CC_003', 'Mubashra Afzal', 'mubashra', '03146241486', 'Hey there!'),
    ('TC_11_006', 'Invalid Phone Validation - Invalid phone number should be rejected', 'FAIL', 'BUG_CC_004', 'Mubashra Afzal', 'mubashra.afzal@gmail.com', 'ABC@123', 'Hello Dosto.'),
    ('TC_11_007', 'Empty Message Validation - Message field should be required', 'PASS', '', 'Mubashra Afzal', 'mubashra.afzal@gmail.com', '03146241486', '')
ON DUPLICATE KEY UPDATE
    test_case_description = VALUES(test_case_description),
    expected_result = VALUES(expected_result),
    bug_id = VALUES(bug_id),
    name = VALUES(name),
    email = VALUES(email),
    phone = VALUES(phone),
    message = VALUES(message);
