# Oasis Dealership
### Car Sales and Rental Management System
**COSC 4120 – Database Applications**

---

## Overview

A full-stack web application for a premium car dealership that supports vehicle browsing, wishlist management, test-drive and rental bookings, demand-based dynamic pricing, and a multi-role management dashboard.

---

## Tech Stack

| Layer       | Technology                        |
|-------------|-----------------------------------|
| Backend     | Python 3.10+, Flask 3.0           |
| Database    | SQLite via Flask-SQLAlchemy        |
| Frontend    | Bootstrap 5.3, Jinja2, custom CSS  |
| Auth        | Flask-Login + Werkzeug password hashing |

---

## Project Structure

```
Oasis-Dealership/
├── app.py              # Flask application + all routes
├── models.py           # SQLAlchemy models (User, Car, Booking, Wishlist)
├── config.py           # Configuration (pricing thresholds, DB URI, etc.)
├── init_db.py          # DB init (safe: creates only if missing) + seed data
├── requirements.txt
├── oasis.db            # SQLite database (generated on first launch)
├── static/
│   ├── css/style.css   # Premium dark theme
│   └── js/main.js
└── templates/
    ├── base.html
    ├── index.html
    ├── auth/           login.html, register.html
    ├── cars/           catalog.html, car_detail.html, compare.html
    ├── customer/       wishlist.html, booking_form.html, my_bookings.html
    ├── manager/        dashboard.html, bookings.html, cars.html, edit_car.html
    ├── top_manager/    dashboard.html, add_car.html, cars.html, reports.html
    └── errors/         403.html, 404.html
```

---

## Quick Start

```bash
# 1. Install dependencies (one time)
pip install -r requirements.txt

# 2. Run — the database is created and seeded automatically on first launch
python app.py
```

Open **http://localhost:5000** in your browser.

The database (`oasis.db`) is created on first run and **never wiped on restart**.  
All users, bookings, and wishlist items persist across restarts.

### Optional: reset the database
```bash
python init_db.py --reset
```

---

## Demo Accounts

| Role         | Username      | Password     |
|--------------|---------------|--------------|
| Top Manager  | `admin`       | `admin123`   |
| Manager      | `manager`     | `manager123` |
| Customer     | `john_doe`    | `customer123`|
| Customer     | `emily_clark` | `customer123`|

---

## Feature Matrix

### Customer
- Register & login with full name, email, phone
- Browse vehicle catalog with search + 5 filters + 5 sort options
- View full car details (specs table, demand meter, fuel consumption)
- Add/remove cars from **Wishlist** (persisted in DB)
- **Compare** up to 2 cars side-by-side (session-based, with Clear button)
- Submit **Test Drive** or **Rental** booking requests
- Live rental price calculator on booking form
- View all personal bookings with status, dates, and cost
- Cancel pending bookings

### Manager
- Dashboard with KPI stats (pending / approved / total bookings)
- View and filter all bookings by status
- **Approve** or **Reject** pending bookings (stock decrements on rental approval only)
- View inventory with demand level and dynamic pricing
- Edit car details: price, stock, color, availability, description

### Top Manager
- All Manager features
- Add new vehicles to inventory (full spec form)
- Delete vehicles (cascades bookings/wishlists)
- Business reports: revenue by type, bookings by status, most booked & most viewed cars

---

## Dynamic Demand Pricing

Rental prices adjust automatically based on page view count:

| Views   | Surcharge | Label  |
|---------|-----------|--------|
| < 10    | +0%       | Low    |
| 10–29   | +7%       | Medium |
| 30–69   | +10%      | High   |
| 70+     | +15%      | Peak   |

The demand badge and pricing are shown on every car card and detail page.

---

## ER Diagram (conceptual)

```
User (1) ─────< Booking (M) >───── (1) Car
User (1) ─────< Wishlist (M) >──── (1) Car
Booking >── reviewed_by ──> User (Manager/TopManager)
```

---

## Database Schema Summary

### users
`id | username | email | password_hash | role | first_name | last_name | phone | created_at`

### cars
`id | make | model | year | category | sale_price | rental_price_base | engine | horsepower | torque | fuel_type | fuel_consumption | transmission | drivetrain | seats | color | mileage | stock | description | image_url | views | is_available | created_at | updated_at`

### bookings
`id | user_id | car_id | booking_type | start_date | end_date | status | total_price | notes | created_at | updated_at | reviewed_by`

### wishlists
`id | user_id | car_id | added_at`  *(unique constraint on user_id + car_id)*
