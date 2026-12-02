-- 1. Hottest city each day
SELECT
    date(w.timestamp) AS day,
    c.name AS city,
    MAX(w.temperature_c) AS max_temp
FROM weather_readings w
JOIN cities c ON c.city_id = w.city_id
GROUP BY day, c.name
HAVING max_temp = (
    SELECT MAX(w2.temperature_c)
    FROM weather_readings w2
    WHERE date(w2.timestamp) = day
)
ORDER BY day;

-- 2. Average temperature per city
SELECT
    c.name AS city,
    ROUND(AVG(w.temperature_c), 2) AS avg_temp
FROM weather_readings w
JOIN cities c ON c.city_id = w.city_id
GROUP BY c.name
ORDER BY avg_temp DESC;

-- 3. Rainy days per city (a day counts if precipitation > 0 at any hour)
SELECT
    c.name AS city,
    COUNT(DISTINCT date(w.timestamp)) AS rainy_days
FROM weather_readings w
JOIN cities c ON c.city_id = w.city_id
WHERE w.precipitation_mm > 0
GROUP BY c.name
ORDER BY rainy_days DESC;

-- 4. City with highest average humidity
SELECT
    c.name AS city,
    ROUND(AVG(w.humidity_pct), 2) AS avg_humidity
FROM weather_readings w
JOIN cities c ON c.city_id = w.city_id
GROUP BY c.name
ORDER BY avg_humidity DESC
LIMIT 1;

-- 5. Daily temperature range (max - min) per city
SELECT
    date(w.timestamp) AS day,
    c.name AS city,
    ROUND(MAX(w.temperature_c) - MIN(w.temperature_c), 2) AS temp_range
FROM weather_readings w
JOIN cities c ON c.city_id = w.city_id
GROUP BY day, c.name
ORDER BY day, temp_range DESC;