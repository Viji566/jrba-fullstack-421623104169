# Aadukalam Sports Arena

Aadukalam Sports Arena is a full-stack web application designed to simplify sports court booking and management. Customers can explore available courts, check booking slots, calculate booking prices, and manage their reservations.

## Features

- Customer registration and login
- View available sports courts
- Check court availability
- Book courts for selected dates and hours
- Dynamic booking price calculation
- Peak-hour pricing (25% additional charge)
- GST calculation (18%)
- View and cancel bookings
- Secure login and role-based access

## Technology Stack

- **Frontend:** HTML, CSS, JavaScript
- **Backend:** Python, Flask
- **Database:** SQLite
- **Testing:** Pytest, Node.js Test Runner
- **Version Control:** Git and GitHub
- **CI/CD:** GitHub Actions

## Project Structure

jrba-fullstack-421623104169/
|-- .github/
|   |-- workflows/
|-- frontend/
|   |-- templates/
|   |-- test/
|-- static/
|-- tests/
|-- app.py
|-- pricing.py
|-- schema.sql
|-- seed.sql
|-- queries.sql
|-- requirements.txt
|-- BUGS.md
|-- README.md

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/Viji566/jrba-fullstack-421623104169.git
cd jrba-fullstack-421623104169
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the environment

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Run the application

```bash
python app.py
```

Open your browser:

`http://127.0.0.1:5000`

## Testing

### Run Python tests

```bash
python -m pytest -v
```

### Run JavaScript tests

```bash
node --test tests/quote.test.js
```

## Booking Pricing Rules

- Booking duration: 1 to 3 hours.
- Operating hours: 06:00 AM to 10:00 PM.
- Peak hours: 06:00 PM onwards.
- Peak-hour surcharge: 25%.
- Weekend surcharge: INR 100 per booked hour.
- GST: 18% on the subtotal.
- GST is rounded to the nearest rupee using half-up rounding.

## Continuous Integration

GitHub Actions automatically runs the Python and JavaScript test suites whenever code is pushed or a pull request is created.

## Author

**Viji**

Full-Stack Application Developer (Fresher)