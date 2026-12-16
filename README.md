# Taxi Booking System

[![Python](https://img.shields.io/badge/Python-3.13-blue?logo=python&logoColor=white)](https://www.python.org/)
[![Python Unit Tests](https://github.com/pujanrasaili/Taxi-Booking-System/actions/workflows/python-tests.yml/badge.svg?branch=main)](https://github.com/pujanrasaili/Taxi-Booking-System/actions/workflows/python-tests.yml)
![Database](https://img.shields.io/badge/Database-SQLite-blue?logo=sqlite)
![GUI](https://img.shields.io/badge/GUI-Tkinter-purple)

A desktop taxi booking application developed using Python, Tkinter,
and SQLite. The system provides separate interfaces for customers,
drivers, and administrators to manage the taxi booking process.

## Features

### Customer
- Account registration and login
- Instant and scheduled ride bookings
- Vehicle type selection
- Pickup and drop-off location selection
- View, update, and cancel bookings
- Fare estimation with time-based surcharges

### Driver
- Self-registration with administrator approval
- View and accept assigned bookings
- Manage trip status: accepted, started, and completed

### Administrator
- Approve or reject driver registrations
- Manage customer and driver records
- View and manage taxi bookings

## Technology Stack

| Technology | Purpose |
|------------|---------|
| Python | Application logic |
| Tkinter | Desktop graphical user interface |
| SQLite | Local database management |
| Pillow | Image processing |
| unittest | Automated unit testing |
| GitHub Actions | Continuous integration |
| Git | Version control |

## Getting Started

### Prerequisites

- Python 3 installed
- Git installed
- Tkinter available in the Python installation

The automated tests run on Python 3.13.

### Installation

1. Clone the repository:

   ```bash
   git clone https://github.com/pujanrasaili/Taxi-Booking-System.git
   cd Taxi-Booking-System
   ```

2. Install the required dependency:

   ```bash
   python -m pip install -r requirements.txt
   ```

3. Initialise the database:

   ```bash
   python database_setup.py
   ```

4. Start the application:

   ```bash
   python start.py
   ```

## Demo Accounts

| Role | Email | Password |
|------|-------|----------|
| Customer | customer@gmail.com | customer123 |
| Driver | ram@gmail.com | ram123 |
| Admin | admin@gmail.com | admin123 |

These are demonstration credentials for local testing only.
Do not use them in a production environment.

## Fare Calculation

| Vehicle Type | Base Fare | Rate per KM |
|--------------|-----------|-------------|
| Bike | Rs. 30 | Rs. 8 |
| Hatchback | Rs. 40 | Rs. 10 |
| Sedan | Rs. 50 | Rs. 12 |
| SUV | Rs. 80 | Rs. 18 |
| Van | Rs. 100 | Rs. 20 |

The standard fare is calculated using:

    Total Fare = Base Fare + (Distance x Rate per KM)

### Time-Based Pricing

| Pricing Period | Time | Multiplier |
|----------------|------|------------|
| Morning peak | 08:00 - 10:00 | 1.5x |
| Evening peak | 17:00 - 20:00 | 1.5x |
| Night | 23:00 - 06:00 | 1.3x |
| Standard | Remaining hours | 1.0x |

Non-positive distances return the base fare without a surcharge.

Distance estimation is simplified for demonstration purposes
and does not use a live mapping service.

## Automated Testing

Run the complete unit test suite:

```bash
python -B -m unittest discover -v
```

The test suite currently contains 76 test methods covering:

- Standard fare calculations
- Vehicle-specific pricing
- Peak-hour pricing and boundaries
- Night-time pricing and boundaries
- Zero and negative distances
- Fractional distances
- Unknown vehicle types
- Valid and invalid pickup-time strings
- Fare breakdown consistency
- Email, password, and phone validation
- Name, licence, and vehicle number validation
- Booking date and time validation
- Location and address validation
- Fare and distance limits
- Non-finite numeric input rejection
- Driver authentication and approval checks
- Incorrect password rejection
- Database connection and booking error handling
- Salted PBKDF2-SHA256 password hashing
- Secure password verification
- Existing password migration
- Authentication across all three user roles
- Driver assignment authorization
- GUI driver eligibility and booking state validation
- Terminal booking input validation
- Database transaction and booking conflict tests
- Booking state and reassignment protection

## Continuous Integration

GitHub Actions automatically runs the unit tests when:

- Changes are pushed to the main branch
- Pull requests target the main branch
- The workflow is triggered manually

The workflow status is displayed at the top of this README.

## Project Structure

```text
Taxi-Booking-System/
|-- .github/
|   `-- workflows/
|       `-- python-tests.yml
|-- .gitignore
|-- admin_dashboard.py
|-- approve_drivers.py
|-- booking.py
|-- cancel_booking.py
|-- config.py
|-- customer_dashboard.py
|-- database_setup.py
|-- driver_dashboard.py
|-- driver_self_register.py
|-- fare_calculator.py
|-- login.py
|-- manage_bookings.py
|-- register.py
|-- register_driver.py
|-- start.py
|-- text_menu.py
|-- update_booking.py
|-- validation_utils.py
|-- view_bookings.py
|-- test_fare_calculator.py
|-- test_fare_boundaries.py
`-- README.md
```

## Limitations

- The application uses a local SQLite database.
- Distance estimates are for demonstration purposes.
- Live GPS tracking and online payments are not implemented.
- The application is intended as a desktop project rather
  than a production ride-sharing platform.

## Author

**Pujan Rasaili**

GitHub: [pujanrasaili](https://github.com/pujanrasaili)
