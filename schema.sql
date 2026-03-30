DROP TABLE IF EXISTS plates;

CREATE TABLE plates (
    id SERIAL PRIMARY KEY,
    image_path VARCHAR(255),
    plate_number VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
