-- DESTRUCTIVE: removes every row from the FasalMitra application tables.
-- TRUNCATE also resets each table's AUTO_INCREMENT counter to 1.
-- Tables and schema remain in place. Run only against smart_crop_db.

USE smart_crop_db;

SET FOREIGN_KEY_CHECKS = 0;

TRUNCATE TABLE area_recommendations;
TRUNCATE TABLE weather_records;
TRUNCATE TABLE soil_samples;
TRUNCATE TABLE farming_zones;
TRUNCATE TABLE recommendations;
TRUNCATE TABLE soil_weather;
TRUNCATE TABLE farmers;

SET FOREIGN_KEY_CHECKS = 1;

-- Confirm that all project tables are empty.
SELECT 'area_recommendations' AS table_name, COUNT(*) AS remaining_rows FROM area_recommendations
UNION ALL SELECT 'weather_records', COUNT(*) FROM weather_records
UNION ALL SELECT 'soil_samples', COUNT(*) FROM soil_samples
UNION ALL SELECT 'farming_zones', COUNT(*) FROM farming_zones
UNION ALL SELECT 'recommendations', COUNT(*) FROM recommendations
UNION ALL SELECT 'soil_weather', COUNT(*) FROM soil_weather
UNION ALL SELECT 'farmers', COUNT(*) FROM farmers;
