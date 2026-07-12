-- Let's query the cleaned CSV file directly using DuckDB.
-- No need to spin up a Postgres server for this, DuckDB handles it nicely.
-- The syntax is basically the same as Postgres anyway.

-- =========================================================
-- 1. Top 10 restaurants by popularity (rating x volume of ratings)

SELECT restaurant, city, "Avg ratings", "Total ratings", popularity_score
FROM swiggy
ORDER BY popularity_score DESC
LIMIT 10;

-- =========================================================
-- 2. City-level summary: restaurant count, avg Price, avg rating, avg delivery time

SELECT
    city,
    COUNT(*) AS restaurant_count,
    ROUND(AVG(Price), 0) AS Avg_Price,
    ROUND(AVG("Avg ratings"), 2) AS Avg_Rating,
    ROUND(AVG("Delivery time"), 1) AS Avg_Delivery_time
FROM swiggy
GROUP BY city
ORDER BY restaurant_count DESC;

-- =========================================================
-- 3. Cuisine performance: which cuisines have the best rating-to-Price ratio?

SELECT
    primary_cuisine,
    COUNT(*) AS restaurant_count,
    ROUND(AVG(Price), 0) AS avg_Price,
    ROUND(AVG("Avg ratings"), 2) AS avg_rating,
    ROUND(AVG("Avg ratings") / (AVG(Price) / 100.0), 3) AS rating_per_100rs
FROM swiggy
GROUP BY primary_cuisine
HAVING COUNT(*) >= 20
ORDER BY rating_per_100rs DESC;

-- =========================================================
-- 4. Delivery speed leaderboard by city (ranked, using window function)

SELECT
    city,
    ROUND(AVG("Delivery time"), 1) AS avg_Delivery_time,
    RANK() OVER (ORDER BY AVG("Delivery time") ASC) AS speed_rank
FROM swiggy
GROUP BY city
ORDER BY speed_rank;

-- =========================================================
-- 5. Price tier vs rating tier cross-tab (does paying more mean better food?)

SELECT
    Price_tier,
    rating_tier,
    COUNT(*) AS restaurant_count
FROM swiggy
GROUP BY Price_tier, rating_tier
ORDER BY Price_tier, rating_tier;

-- =========================================================
-- 6. Underrated gems: high rating, low Total ratings, budget Price
--    (good candidates for promotion/marketing push)

SELECT restaurant, city, area, Price, "Avg ratings", "Total ratings"
FROM swiggy
WHERE "Avg ratings" >= 4.3
  AND "Total ratings" < (SELECT PERCENTILE_CONT(0.25) WITHIN GROUP (ORDER BY "Total ratings") FROM swiggy)
  AND Price_tier IN ('Budget (<200)', 'Mid (200-400)')
ORDER BY "Avg ratings" DESC
LIMIT 20;

-- =========================================================
-- 7. Area-level saturation: which areas are overcrowded with restaurants?

SELECT
    city,
    area,
    COUNT(*) AS restaurant_count,
    ROUND(AVG("Avg ratings"), 2) AS avg_rating
FROM swiggy
GROUP BY city, area
ORDER BY restaurant_count DESC
LIMIT 15;

-- =========================================================
-- 8. Running percentile rank of each restaurant's popularity within its city
--    (window function — common interview ask)

SELECT
    restaurant,
    city,
    popularity_score,
    ROUND(PERCENT_RANK() OVER (PARTITION BY city ORDER BY popularity_score), 3) AS city_percentile_rank
FROM swiggy
ORDER BY city, city_percentile_rank DESC;

-- =========================================================
-- 9. Cuisine diversity index per city (distinct cuisines / total restaurants)

SELECT
    city,
    COUNT(DISTINCT primary_cuisine) AS distinct_cuisines,
    COUNT(*) AS total_restaurants,
    ROUND(COUNT(DISTINCT primary_cuisine) * 1.0 / COUNT(*), 3) AS diversity_index
FROM swiggy
GROUP BY city
ORDER BY diversity_index DESC;

-- =========================================================
-- 10. Delivery time outliers per city (restaurants more than 1.5x the city's
--     median delivery time — candidates for logistics review)

WITH city_medians AS (
    SELECT city, MEDIAN("Delivery time") AS median_delivery
    FROM swiggy
    GROUP BY city
)
SELECT s.restaurant, s.city, s."Delivery time", c.median_delivery
FROM swiggy s
JOIN city_medians c ON s.city = c.city
WHERE s."Delivery time" > 1.5 * c.median_delivery
ORDER BY s."Delivery time" DESC
LIMIT 20;
