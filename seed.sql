
-- 1. Insert Test Customer
INSERT INTO users (name, email, password_hash, role)
VALUES ('Test Customer', 'test@example.com', 'temporary_hash', 'customer');

-- 2. Insert Courts
INSERT INTO courts (name, sport, price_per_hour, is_active)
VALUES
    ('Football Court 1', 'Football', 1000, 1),
    ('Badminton Court 1', 'Badminton', 300, 1),
    ('Badminton Court 2', 'Badminton', 300, 1),
    ('Cricket Ground 1', 'Cricket', 400, 1);

-- 3. Insert Booking
INSERT INTO bookings (
    user_id, court_id, play_date,
    start_hour, hours, amount, status
)
VALUES (
    1, 1, '2026-12-15',
    10, 2, 2000, 'booked'
);