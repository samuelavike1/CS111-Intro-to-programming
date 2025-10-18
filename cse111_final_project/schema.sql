CREATE DATABASE IF NOT EXISTS fxdb;
USE fxdb;

CREATE TABLE IF NOT EXISTS fx_rates (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  base_ccy   CHAR(3) NOT NULL,
  quote_ccy  CHAR(3) NOT NULL,
  rate_date  DATE    NOT NULL,
  rate_value DECIMAL(18,8) NOT NULL,
  UNIQUE KEY uq_fx (base_ccy, quote_ccy, rate_date)
);
