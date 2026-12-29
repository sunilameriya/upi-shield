CREATE DATABASE IF NOT EXISTS upi_shield;
USE upi_shield;

CREATE TABLE users (
  user_id INT PRIMARY KEY,
  city VARCHAR(40),
  age_group VARCHAR(10),
  usual_amount DECIMAL(12,2)
);
CREATE TABLE payees (
  payee_id INT PRIMARY KEY,
  upi_id VARCHAR(60) UNIQUE,
  payee_type VARCHAR(10),
  created_date DATE
);
CREATE TABLE transactions (
  txn_id INT PRIMARY KEY,
  user_id INT NOT NULL,
  payee_id INT NOT NULL,
  txn_time DATETIME NOT NULL,
  amount DECIMAL(12,2) NOT NULL,
  new_device TINYINT,
  on_call TINYINT,
  is_fraud TINYINT,
  fraud_type VARCHAR(30),
  FOREIGN KEY (user_id) REFERENCES users(user_id),
  FOREIGN KEY (payee_id) REFERENCES payees(payee_id)
);
CREATE TABLE alerts (
  alert_id INT AUTO_INCREMENT PRIMARY KEY,
  txn_id INT NOT NULL,
  risk_score DECIMAL(5,4),
  reason VARCHAR(255),
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (txn_id) REFERENCES transactions(txn_id)
);
