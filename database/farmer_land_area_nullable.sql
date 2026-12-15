USE smart_crop_db;

ALTER TABLE farmers
    MODIFY COLUMN land_area DECIMAL(10, 2) NULL DEFAULT NULL;
