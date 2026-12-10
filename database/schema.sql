-- Digital Archive of Indian Medicinal Plants
-- Normalized Relational Schema (SQLite 3)

PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS categories (
    category_id INTEGER PRIMARY KEY AUTOINCREMENT,
    category_name TEXT NOT NULL UNIQUE,
    description TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS plants (
    plant_id INTEGER PRIMARY KEY AUTOINCREMENT,
    plant_name TEXT NOT NULL UNIQUE,
    scientific_name TEXT NOT NULL UNIQUE,
    local_names TEXT NOT NULL,
    description TEXT NOT NULL,
    medicinal_uses TEXT NOT NULL,
    traditional_applications TEXT NOT NULL,
    health_benefits TEXT NOT NULL,
    precautions TEXT NOT NULL,
    image_path TEXT NOT NULL,
    source_reference TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS plant_categories (
    plant_id INTEGER NOT NULL,
    category_id INTEGER NOT NULL,
    PRIMARY KEY (plant_id, category_id),
    FOREIGN KEY (plant_id) REFERENCES plants(plant_id) ON DELETE CASCADE,
    FOREIGN KEY (category_id) REFERENCES categories(category_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS plant_images (
    image_id INTEGER PRIMARY KEY AUTOINCREMENT,
    plant_id INTEGER NOT NULL,
    image_path TEXT NOT NULL,
    image_description TEXT NOT NULL,
    UNIQUE (plant_id, image_path),
    FOREIGN KEY (plant_id) REFERENCES plants(plant_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS feedback (
    feedback_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_name TEXT NOT NULL,
    email TEXT NOT NULL,
    subject TEXT NOT NULL,
    message TEXT NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_plants_name ON plants(plant_name);
CREATE INDEX IF NOT EXISTS idx_plants_scientific ON plants(scientific_name);
CREATE INDEX IF NOT EXISTS idx_plant_categories_cat ON plant_categories(category_id);
CREATE INDEX IF NOT EXISTS idx_feedback_created ON feedback(created_at);
