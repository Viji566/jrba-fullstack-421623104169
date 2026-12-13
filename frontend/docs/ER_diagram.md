
# Aadukalam Sports Arena – ER Diagram

## Entities

### USERS
- id (Primary Key)
- name
- email
- password_hash
- role

### COURTS
- id (Primary Key)
- name
- sport
- price_per_hour
- is_active

### BOOKINGS
- id (Primary Key)
- user_id (Foreign Key → USERS.id)
- court_id (Foreign Key → COURTS.id)
- play_date
- start_hour
- hours
- amount
- status

## Relationships

1. USERS (1) → (N) BOOKINGS
2. COURTS (1) → (N) BOOKINGS
