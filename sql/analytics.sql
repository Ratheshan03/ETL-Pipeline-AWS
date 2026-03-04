-- sql/analytics.sql

-- Query 1: Top 10 Categories by Revenue Proxy (Based on Pricing Tier Count)
-- This measures popularity and concentration per category.
-- Performance: Utilizes idx_restaurants_category to group quickly.
SELECT 
    category,
    COUNT(*) as total_restaurants,
    ROUND(AVG(rating), 2) as average_rating
FROM 
    restaurants
WHERE 
    category IS NOT NULL
GROUP BY 
    category
ORDER BY 
    total_restaurants DESC
LIMIT 10;


-- Query 2: Monthly Growth Analysis
-- Analyzes how many restaurants were created each month over the years
-- Performance: idx_restaurants_rating_date helps in querying across dates if filtered.
SELECT 
    DATE_TRUNC('month', created_date) as creation_month,
    COUNT(*) as restaurants_added
FROM 
    restaurants
WHERE 
    created_date IS NOT NULL
GROUP BY 
    DATE_TRUNC('month', created_date)
ORDER BY 
    creation_month DESC;


-- Query 3: Average Rating by Country (Only considering highly rated areas)
-- This finds geographic locations with best-rated restaurants (>4.0)
-- Performance: Utilizes idx_restaurants_country and rating index efficiently.
SELECT 
    country,
    COUNT(*) as num_high_rated_restaurants,
    ROUND(AVG(rating), 2) as average_rating
FROM 
    restaurants
WHERE 
    rating >= 4.0
GROUP BY 
    country
ORDER BY 
    average_rating DESC, num_high_rated_restaurants DESC
LIMIT 10;
