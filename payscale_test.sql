CREATE DATABASE paycycle_test;
SHOW DATABASES;
USE paycycle_test;
SELECT DATABASE();
CREATE TABLE IF NOT EXISTS payments(
 payment_id INT AUTO_INCREMENT PRIMARY KEY,
    payment_date DATE NOT NULL,
    month_key CHAR(7) NOT NULL,
    amount DECIMAL(12, 2) NOT NULL,
    source_label VARCHAR(50) NOT NULL,
    payment_method VARCHAR(50) NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_positive_amount CHECK (amount > 0)
);
SHOW TABLES;
DESCRIBE payments;
CREATE TABLE IF NOT EXISTS monthly_summaries(
month_key CHAR(7) PRIMARY KEY,
total_income DECIMAL(12, 2) NOT NULL,
payment_count INT NOT NULL,
mom_change_pct DECIMAL(7, 2) NOT NULL DEFAULT 0.00,
updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);
SHOW TABLES;
DESCRIBE monthly_summaries;
INSERT INTO payments (payment_date, month_key, amount, source_label, payment_method)
VALUES
    ('2026-11-05', '2026-11', 25000.00, 'Salary', 'Bank Card'),
    ('2026-11-20', '2026-11', 25000.00, 'Salary', 'Bank Card'),
    ('2026-12-05', '2026-12', 27000.00, 'Salary', 'Bank Card'),
    ('2026-12-20', '2026-12', 26000.00, 'Salary', 'Bank Card');
SELECT * FROM payments;
INSERT INTO payments (payment_date, month_key, amount, source_label, payment_method)
VALUES ('2026-02-30', '2026-02', 10000.00, 'Salary', 'Bank Card');
SELECT * FROM payments; 
SELECT
    month_key,
    SUM(amount) AS total_income,
    COUNT(*) AS payment_count
FROM payments
GROUP BY month_key
ORDER BY month_key ASC;
START TRANSACTION;
DELETE FROM payments WHERE payment_id = 1;
SELECT * FROM payments
ROLLBACK;
SELECT * FROM payments;
SHOW TABLE STATUS LIKE 'payments';
START TRANSACTION;
DELETE FROM payments WHERE payment_id = 2;
SELECT * FROM payments;
ROLLBACK;
SELECT * FROM payments;
TRUNCATE TABLE payments;

