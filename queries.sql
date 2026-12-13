
-- Q1. Display all active courts
SELECT *
FROM courts
WHERE is_active = 1;


-- Q2. Display all bookings with customer details
SELECT
    bookings.id AS booking_id,
    users.name AS customer_name,
    users.email,
    courts.name AS court_name,
    bookings.play_date,
    bookings.start_hour,
    bookings.hours,
    bookings.amount,
    bookings.status
FROM bookings
JOIN users ON bookings.user_id = users.id
JOIN courts ON bookings.court_id = courts.id;


-- Q3. Display bookings for a particular date
SELECT *
FROM bookings
WHERE play_date = '2026-12-15'
AND status = 'booked';


-- Q4. Calculate total booking revenue
SELECT SUM(amount) AS total_revenue
FROM bookings
WHERE status = 'booked';


-- Q5. Count total bookings for each court
SELECT
    courts.name AS court_name,
    COUNT(bookings.id) AS total_bookings
FROM courts
LEFT JOIN bookings ON courts.id = bookings.court_id
GROUP BY courts.id, courts.name;