-- Safe additive migration for existing farming_zones installations.
-- Adds optional coverage text only when the column is absent; keeps all rows.
USE smart_crop_db;
SET @coverage_column_exists = (
  SELECT COUNT(*) FROM information_schema.COLUMNS
  WHERE TABLE_SCHEMA = DATABASE()
    AND TABLE_NAME = 'farming_zones'
    AND COLUMN_NAME = 'coverage_description'
);
SET @coverage_migration = IF(
  @coverage_column_exists = 0,
  'ALTER TABLE farming_zones ADD COLUMN coverage_description TEXT NULL AFTER boundary_geojson',
  'SELECT "coverage_description already exists"'
);
PREPARE coverage_stmt FROM @coverage_migration;
EXECUTE coverage_stmt;
DEALLOCATE PREPARE coverage_stmt;

-- Allow corrected/repeated submissions for the same point and date.
-- Older rows are retained and marked non-current by the application when replaced.
SET @sample_index_exists = (
  SELECT COUNT(*) FROM information_schema.STATISTICS
  WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'soil_samples'
    AND INDEX_NAME = 'uq_sample_point_date'
);
SET @drop_sample_index = IF(
  @sample_index_exists > 0,
  'ALTER TABLE soil_samples DROP INDEX uq_sample_point_date',
  'SELECT "sample index already absent"'
);
PREPARE sample_index_stmt FROM @drop_sample_index;
EXECUTE sample_index_stmt;
DEALLOCATE PREPARE sample_index_stmt;

SET @sample_current_exists = (
  SELECT COUNT(*) FROM information_schema.COLUMNS
  WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'soil_samples'
    AND COLUMN_NAME = 'is_current'
);
SET @add_sample_current = IF(
  @sample_current_exists = 0,
  'ALTER TABLE soil_samples ADD COLUMN is_current BOOLEAN NOT NULL DEFAULT TRUE AFTER remarks',
  'SELECT "is_current already exists"'
);
PREPARE sample_current_stmt FROM @add_sample_current;
EXECUTE sample_current_stmt;
DEALLOCATE PREPARE sample_current_stmt;
