"""
Database initialisation helper.

  python init_db.py          — safe: creates tables + seeds only if DB is empty
  python init_db.py --reset  — drops everything and re-seeds from scratch

Called automatically by app.py on startup via init_if_needed().
"""
import sys
from app import app, db
from models import User, Car, Booking, Wishlist
from datetime import date, timedelta


# Realistic mixed fleet: budget → mid-range → premium → luxury
CARS = [
    # ── BUDGET ─────────────────────────────────────────
    {
        "make": "Toyota", "model": "Camry LE", "year": 2024,
        "category": "Sedan", "sale_price": 27_500,
        "rental_price_base": 65,
        "engine": "2.5L 4-Cylinder", "horsepower": 203, "torque": 184,
        "fuel_type": "Gasoline", "fuel_consumption": 7.8,
        "transmission": "Automatic", "drivetrain": "FWD",
        "seats": 5, "color": "Midnight Black Metallic",
        "mileage": 0, "stock": 10, "views": 45,
        "description": (
            "The Toyota Camry LE is America's best-selling sedan for a reason. "
            "Reliable, fuel-efficient, and comfortable — it's the sensible daily driver "
            "that delivers everything you need without compromise."
        ),
        "image_url": "https://images.unsplash.com/photo-1621007947382-bb3c3994e3fb?w=800&q=80",
    },
    {
        "make": "Honda", "model": "Civic Si", "year": 2024,
        "category": "Sedan", "sale_price": 23_900,
        "rental_price_base": 60,
        "engine": "1.5L Turbo 4-Cylinder", "horsepower": 200, "torque": 192,
        "fuel_type": "Gasoline", "fuel_consumption": 7.5,
        "transmission": "Manual", "drivetrain": "FWD",
        "seats": 5, "color": "Rallye Red",
        "mileage": 0, "stock": 10, "views": 5,
        "description": (
            "The Civic Si sharpens everyday commuting with a rev-happy 1.5L turbo, "
            "a slick 6-speed manual, and sport-tuned suspension — all wrapped in "
            "Honda's legendary reliability."
        ),
        "image_url": "https://images.unsplash.com/photo-1606664515524-ed2f786a0bd6?w=800&q=80",
    },
    {
        "make": "Hyundai", "model": "Elantra N", "year": 2024,
        "category": "Sedan", "sale_price": 32_600,
        "rental_price_base": 80,
        "engine": "2.0L Turbo 4-Cylinder", "horsepower": 276, "torque": 289,
        "fuel_type": "Gasoline", "fuel_consumption": 9.1,
        "transmission": "Dual-Clutch", "drivetrain": "FWD",
        "seats": 5, "color": "Performance Blue",
        "mileage": 0, "stock": 10, "views": 21,
        "description": (
            "The Elantra N punches well above its price bracket. "
            "With 276 hp, launch control, and an N-DCT gearbox with rev-matching, "
            "it outperforms cars twice its price on the track."
        ),
        "image_url": "https://images.unsplash.com/photo-1549317661-bd32c8ce0db2?w=800&q=80",
    },
    {
        "make": "Toyota", "model": "RAV4 Adventure", "year": 2024,
        "category": "SUV", "sale_price": 35_800,
        "rental_price_base": 90,
        "engine": "2.5L 4-Cylinder", "horsepower": 203, "torque": 184,
        "fuel_type": "Gasoline", "fuel_consumption": 8.9,
        "transmission": "Automatic", "drivetrain": "AWD",
        "seats": 5, "color": "Lunar Rock",
        "mileage": 0, "stock": 10, "views": 58,
        "description": (
            "The RAV4 Adventure lives up to its name with all-wheel drive, "
            "increased ground clearance, and a rugged design — the most capable RAV4 "
            "for weekend escapes and everyday errands alike."
        ),
        "image_url": "https://images.unsplash.com/photo-1519641471654-76ce0107ad1b?w=800&q=80",
    },

    # ── MID-RANGE ─────────────────────────────────────────
    {
        "make": "Volkswagen", "model": "Golf GTI", "year": 2024,
        "category": "Coupe", "sale_price": 34_200,
        "rental_price_base": 95,
        "engine": "2.0L Turbo 4-Cylinder", "horsepower": 241, "torque": 273,
        "fuel_type": "Gasoline", "fuel_consumption": 8.5,
        "transmission": "Dual-Clutch", "drivetrain": "FWD",
        "seats": 5, "color": "Tornado Red",
        "mileage": 0, "stock": 10, "views": 67,
        "description": (
            "The Golf GTI is the original hot hatch and still the benchmark. "
            "A 241 hp turbo engine, plaid seats, and razor-sharp handling make "
            "every journey genuinely fun — even the grocery run."
        ),
        "image_url": "https://images.unsplash.com/photo-1593941707882-a5bba14938c7?w=800&q=80",
    },
    {
        "make": "Ford", "model": "Mustang GT Premium", "year": 2024,
        "category": "Coupe", "sale_price": 42_500,
        "rental_price_base": 120,
        "engine": "5.0L V8 Coyote", "horsepower": 486, "torque": 418,
        "fuel_type": "Gasoline", "fuel_consumption": 13.5,
        "transmission": "Manual", "drivetrain": "RWD",
        "seats": 4, "color": "Grabber Blue",
        "mileage": 0, "stock": 10, "views": 88,
        "description": (
            "The Mustang GT remains the icon of American muscle. "
            "A naturally aspirated 5.0L V8 roars to 486 hp with an exhaust note "
            "no turbocharged engine can replicate."
        ),
        "image_url": "https://images.unsplash.com/photo-1544636331-e26879cd4d9b?w=800&q=80",
    },
    {
        "make": "Subaru", "model": "WRX STI", "year": 2024,
        "category": "Sedan", "sale_price": 40_800,
        "rental_price_base": 115,
        "engine": "2.4L Turbo Boxer-4", "horsepower": 271, "torque": 258,
        "fuel_type": "Gasoline", "fuel_consumption": 10.9,
        "transmission": "Manual", "drivetrain": "AWD",
        "seats": 5, "color": "World Rally Blue",
        "mileage": 0, "stock": 10, "views": 29,
        "description": (
            "The WRX STI inherits Subaru's legendary rally DNA. "
            "Symmetrical AWD, a sport-tuned suspension, and a boxer engine provide "
            "all-weather confidence with genuine performance character."
        ),
        "image_url": "https://images.unsplash.com/photo-1503376780353-7e6692767b70?w=800&q=80",
    },
    {
        "make": "BMW", "model": "330i M Sport", "year": 2024,
        "category": "Sedan", "sale_price": 49_500,
        "rental_price_base": 140,
        "engine": "2.0L TwinPower Turbo I4", "horsepower": 255, "torque": 295,
        "fuel_type": "Gasoline", "fuel_consumption": 8.0,
        "transmission": "Automatic", "drivetrain": "RWD",
        "seats": 5, "color": "Alpine White",
        "mileage": 0, "stock": 10, "views": 43,
        "description": (
            "The 3 Series 330i M Sport defines the sports sedan segment. "
            "Sharp rear-wheel-drive dynamics, a supple interior, and BMW's trademark "
            "driving pleasure make it the benchmark compact luxury car."
        ),
        "image_url": "https://images.unsplash.com/photo-1555215695-3004980ad54e?w=800&q=80",
    },

    # ── PREMIUM ─────────────────────────────────────────
    {
        "make": "Audi", "model": "RS6 Avant", "year": 2024,
        "category": "Sedan", "sale_price": 118_000,
        "rental_price_base": 340,
        "engine": "4.0L TFSI V8 Biturbo", "horsepower": 591, "torque": 800,
        "fuel_type": "Gasoline", "fuel_consumption": 11.9,
        "transmission": "Automatic", "drivetrain": "AWD",
        "seats": 5, "color": "Nardo Grey",
        "mileage": 0, "stock": 10, "views": 76,
        "description": (
            "The RS6 Avant is the family wagon that embarrasses supercars. "
            "591 hp, quattro AWD, and a 0-100 km/h time of 3.6 seconds — "
            "wrapped in a practical estate body that swallows a family's luggage."
        ),
        "image_url": "https://images.unsplash.com/photo-1614026480209-cd9934144671?w=800&q=80",
    },
    {
        "make": "Porsche", "model": "911 Carrera S", "year": 2024,
        "category": "Coupe", "sale_price": 132_000,
        "rental_price_base": 380,
        "engine": "3.0L Twin-Turbo Flat-6", "horsepower": 443, "torque": 530,
        "fuel_type": "Gasoline", "fuel_consumption": 10.5,
        "transmission": "PDK", "drivetrain": "RWD",
        "seats": 4, "color": "GT Silver Metallic",
        "mileage": 0, "stock": 10, "views": 54,
        "description": (
            "The 911 Carrera S has been the world's greatest sports car for six decades. "
            "Its rear-mounted flat-six, perfect balance, and unmatched everyday usability "
            "make it the sports car you could drive every single day."
        ),
        "image_url": "https://images.unsplash.com/photo-1616422285623-13ff0162193c?w=800&q=80",
    },
    {
        "make": "Mercedes-Benz", "model": "AMG C63 S E Performance", "year": 2024,
        "category": "Sedan", "sale_price": 94_000,
        "rental_price_base": 270,
        "engine": "2.0L Turbo 4-Cyl + Electric Motor", "horsepower": 671, "torque": 1020,
        "fuel_type": "Plug-in Hybrid", "fuel_consumption": 7.6,
        "transmission": "Automatic", "drivetrain": "AWD",
        "seats": 5, "color": "High-Tech Silver",
        "mileage": 0, "stock": 10, "views": 33,
        "description": (
            "The new AMG C63 is a technological tour de force: a Formula 1-derived "
            "2.0L 4-cylinder paired with an electric rear axle for a combined 671 hp "
            "and 1,020 Nm — making it the world's most powerful compact sedan."
        ),
        "image_url": "https://images.unsplash.com/photo-1563720360172-67b8f3dce741?w=800&q=80",
    },
    {
        "make": "Tesla", "model": "Model S Plaid", "year": 2024,
        "category": "Electric", "sale_price": 108_000,
        "rental_price_base": 310,
        "engine": "Tri-Motor Electric", "horsepower": 1020, "torque": 1420,
        "fuel_type": "Electric", "fuel_consumption": 0.0,
        "transmission": "Single-Speed", "drivetrain": "AWD",
        "seats": 5, "color": "Midnight Silver",
        "mileage": 0, "stock": 10, "views": 72,
        "description": (
            "The Model S Plaid redefines performance with 1,020 hp from three "
            "electric motors. It covers 0-100 km/h in under 2.1 seconds and "
            "offers a 560 km range on a single charge — no compromises."
        ),
        "image_url": "https://images.unsplash.com/photo-1560958089-b8a1929cea89?w=800&q=80",
    },

    # ── LUXURY ─────────────────────────────────────────
    {
        "make": "BMW", "model": "M5 Competition", "year": 2024,
        "category": "Sedan", "sale_price": 142_000,
        "rental_price_base": 420,
        "engine": "4.4L Twin-Turbo V8", "horsepower": 617, "torque": 750,
        "fuel_type": "Gasoline", "fuel_consumption": 11.8,
        "transmission": "Automatic", "drivetrain": "AWD",
        "seats": 5, "color": "Frozen Dark Grey",
        "mileage": 0, "stock": 10, "views": 97,
        "description": (
            "The BMW M5 Competition is the pinnacle of performance sedans. "
            "A 4.4L twin-turbo V8 producing 617 hp rockets it to 100 km/h "
            "in 3.3 seconds while offering genuine everyday luxury."
        ),
        "image_url": "https://images.unsplash.com/photo-1617788138017-80ad40651399?w=800&q=80",
    },
    {
        "make": "Lamborghini", "model": "Huracán EVO", "year": 2024,
        "category": "Coupe", "sale_price": 248_000,
        "rental_price_base": 750,
        "engine": "5.2L Naturally Aspirated V10", "horsepower": 631, "torque": 600,
        "fuel_type": "Gasoline", "fuel_consumption": 17.4,
        "transmission": "Dual-Clutch", "drivetrain": "AWD",
        "seats": 2, "color": "Arancio Borealis",
        "mileage": 0, "stock": 10, "views": 134,
        "description": (
            "The Huracán EVO delivers the pure naturally aspirated V10 experience — "
            "a 8,500 rpm screaming soundtrack, 0-100 km/h in 2.9 seconds, and "
            "a shape that stops traffic on every street it graces."
        ),
        "image_url": "https://images.unsplash.com/photo-1592198084033-aade902d1aae?w=800&q=80",
    },
    {
        "make": "Rolls-Royce", "model": "Spectre", "year": 2024,
        "category": "Electric", "sale_price": 420_000,
        "rental_price_base": 1200,
        "engine": "Dual-Motor Electric", "horsepower": 577, "torque": 900,
        "fuel_type": "Electric", "fuel_consumption": 0.0,
        "transmission": "Single-Speed", "drivetrain": "AWD",
        "seats": 4, "color": "Black Diamond",
        "mileage": 0, "stock": 10, "views": 161,
        "description": (
            "The Rolls-Royce Spectre is the world's most silent car and the brand's "
            "first fully electric model. 576 hand-placed acoustic layers silence the world "
            "while 577 hp glides you forward in absolute whisper-quiet luxury."
        ),
        "image_url": "https://images.unsplash.com/photo-1631295868223-63265b40d9e4?w=800&q=80",
    },
]


def _seed_data():
    """Insert all demo users, cars, bookings and wishlists."""
    # --- Users ---
    top_mgr = User(
        username='admin', email='admin@oasisdealership.com',
        role='top_manager', first_name='Alexander', last_name='Reed',
        phone='+1-555-000-0001'
    )
    top_mgr.set_password('admin123')

    mgr = User(
        username='manager', email='manager@oasisdealership.com',
        role='manager', first_name='Sophia', last_name='Grant',
        phone='+1-555-000-0002'
    )
    mgr.set_password('manager123')

    c1 = User(
        username='john_doe', email='john@example.com',
        role='customer', first_name='John', last_name='Doe',
        phone='+1-555-100-0001'
    )
    c1.set_password('customer123')

    c2 = User(
        username='emily_clark', email='emily@example.com',
        role='customer', first_name='Emily', last_name='Clark',
        phone='+1-555-100-0002'
    )
    c2.set_password('customer123')

    db.session.add_all([top_mgr, mgr, c1, c2])
    db.session.flush()

    # --- Cars ---
    car_objects = []
    for data in CARS:
        car = Car(**data)
        db.session.add(car)
        car_objects.append(car)
    db.session.flush()

    # --- Bookings ---
    today = date.today()
    bookings = [
        Booking(
            user_id=c1.id, car_id=car_objects[0].id,
            booking_type='test_drive',
            start_date=today + timedelta(days=3),
            end_date=None, status='pending', total_price=0,
            notes='Please have the car ready by 10 AM.'
        ),
        Booking(
            user_id=c1.id, car_id=car_objects[4].id,
            booking_type='rental',
            start_date=today + timedelta(days=7),
            end_date=today + timedelta(days=12),
            status='approved', total_price=car_objects[4].dynamic_rental_price * 5,
            notes='Weekend trip.'
        ),
        Booking(
            user_id=c2.id, car_id=car_objects[11].id,
            booking_type='rental',
            start_date=today + timedelta(days=1),
            end_date=today + timedelta(days=4),
            status='pending', total_price=car_objects[11].dynamic_rental_price * 3,
            notes=''
        ),
        Booking(
            user_id=c2.id, car_id=car_objects[13].id,
            booking_type='test_drive',
            start_date=today + timedelta(days=5),
            end_date=None, status='rejected', total_price=0,
            notes='No available slots on requested date.'
        ),
        Booking(
            user_id=c1.id, car_id=car_objects[7].id,
            booking_type='rental',
            start_date=today - timedelta(days=10),
            end_date=today - timedelta(days=5),
            status='completed', total_price=car_objects[7].dynamic_rental_price * 5,
            notes='Returned on time in excellent condition.'
        ),
    ]
    db.session.add_all(bookings)

    # --- Wishlists ---
    wishlists = [
        Wishlist(user_id=c1.id, car_id=car_objects[5].id),
        Wishlist(user_id=c1.id, car_id=car_objects[9].id),
        Wishlist(user_id=c1.id, car_id=car_objects[12].id),
        Wishlist(user_id=c2.id, car_id=car_objects[13].id),
        Wishlist(user_id=c2.id, car_id=car_objects[14].id),
    ]
    db.session.add_all(wishlists)

    db.session.commit()
    print("✓ Database seeded successfully.")
    print(f"  {len(car_objects)} vehicles | 4 users | {len(bookings)} bookings\n")
    _print_accounts()


def _print_accounts():
    print("Demo accounts:")
    print("  Top Manager → username: admin       | password: admin123")
    print("  Manager     → username: manager     | password: manager123")
    print("  Customer    → username: john_doe    | password: customer123")
    print("  Customer    → username: emily_clark | password: customer123")


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def init_if_needed():
    """
    Create tables if they don't exist, then seed demo data if the
    users table is empty.  Safe to call on every app startup.
    """
    db.create_all()                          # no-op when tables already exist
    if User.query.first() is None:
        print("  First run — seeding demo data...")
        _seed_data()
    # else: DB already has data, leave it untouched


def reset_db():
    """Drop everything and re-seed. Destructive — use only when intended."""
    print("  Resetting database...")
    db.drop_all()
    db.create_all()
    _seed_data()


# ---------------------------------------------------------------------------
# CLI entry point
# ---------------------------------------------------------------------------

if __name__ == '__main__':
    with app.app_context():
        if '--reset' in sys.argv:
            reset_db()
        else:
            init_if_needed()
