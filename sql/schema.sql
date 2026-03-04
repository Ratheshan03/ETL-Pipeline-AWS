-- sql/schema.sql

-- Drop table if it exists
DROP TABLE IF EXISTS restaurants;

-- Create the restaurants table
CREATE TABLE restaurants (
    id SERIAL PRIMARY KEY, -- We use SERIAL to allow dynamic ids if needed, but original id is preserved
    original_id INT NOT NULL, 
    name VARCHAR(255) NOT NULL,
    category VARCHAR(100),
    price VARCHAR(50),
    rating NUMERIC(3, 1),
    country VARCHAR(100),
    created_date DATE,
    inserted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexes to improve performance
-- 1. Index on category for categorical aggregations
CREATE INDEX idx_restaurants_category ON restaurants(category);

-- 2. Index on country for geographical analysis
CREATE INDEX idx_restaurants_country ON restaurants(country);

-- 3. Composite Index on rating and created_date for analytical filtering
CREATE INDEX idx_restaurants_rating_date ON restaurants(rating, created_date);
