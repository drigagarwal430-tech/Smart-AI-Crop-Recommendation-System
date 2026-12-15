-- Additive area-based schema. Safe to run against an existing smart_crop_db:
-- creates new tables only; does not drop or rewrite existing farmer records.
USE smart_crop_db;

CREATE TABLE IF NOT EXISTS farming_zones (
 zone_id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
 zone_name VARCHAR(160) NOT NULL,
 state_name VARCHAR(120) NOT NULL,
 district_name VARCHAR(120) NOT NULL,
 block_name VARCHAR(120) NOT NULL,
 locality_name VARCHAR(160) NOT NULL,
 latitude DECIMAL(10,7) NOT NULL,
 longitude DECIMAL(10,7) NOT NULL,
 is_verified BOOLEAN NOT NULL DEFAULT FALSE,
 is_active BOOLEAN NOT NULL DEFAULT TRUE,
 boundary_geojson JSON NULL,
 coverage_description TEXT NULL,
 notes TEXT NULL,
 created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
 UNIQUE KEY uq_zone (state_name,district_name,locality_name,zone_name),
 KEY idx_zone_search (state_name,district_name,is_verified,is_active)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS soil_samples (
 sample_id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
 zone_id BIGINT UNSIGNED NOT NULL,
 point_identifier VARCHAR(120) NOT NULL,
 latitude DECIMAL(10,7) NOT NULL,
 longitude DECIMAL(10,7) NOT NULL,
 nitrogen DOUBLE NOT NULL, phosphorus DOUBLE NOT NULL, potassium DOUBLE NOT NULL, ph DOUBLE NOT NULL,
 collected_on DATE NOT NULL,
 source VARCHAR(255) NULL, remarks TEXT NULL,
 is_current BOOLEAN NOT NULL DEFAULT TRUE,
 created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
 KEY idx_sample_point_history (zone_id,point_identifier,collected_on,sample_id),
 CONSTRAINT fk_sample_zone FOREIGN KEY(zone_id) REFERENCES farming_zones(zone_id)
  ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS weather_records (
 weather_id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
 zone_id BIGINT UNSIGNED NOT NULL,
 observed_on DATE NOT NULL,
 temperature DOUBLE NULL,
 humidity DOUBLE NULL,
 precipitation_mm DOUBLE NULL,
 source VARCHAR(120) NOT NULL,
 fetched_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
 UNIQUE KEY uq_weather_day (zone_id,observed_on,source),
 CONSTRAINT fk_weather_zone FOREIGN KEY(zone_id) REFERENCES farming_zones(zone_id)
  ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS area_recommendations (
 recommendation_id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
 zone_id BIGINT UNSIGNED NOT NULL,
 soil_sample_count INT UNSIGNED NOT NULL,
 soil_period_start DATE NOT NULL,
 soil_period_end DATE NOT NULL,
 nitrogen DOUBLE NOT NULL, phosphorus DOUBLE NOT NULL, potassium DOUBLE NOT NULL, ph DOUBLE NOT NULL,
 temperature DOUBLE NOT NULL, humidity DOUBLE NOT NULL, rainfall DOUBLE NOT NULL,
 rainfall_period_days SMALLINT UNSIGNED NOT NULL,
 recommended_crop VARCHAR(100) NOT NULL,
 ranking_json JSON NOT NULL,
 predicted_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
 CONSTRAINT fk_recommendation_zone FOREIGN KEY(zone_id) REFERENCES farming_zones(zone_id)
  ON DELETE RESTRICT,
 KEY idx_recommendation_history(zone_id,predicted_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
