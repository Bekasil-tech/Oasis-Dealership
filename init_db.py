"""
Run once to create tables and seed the database with realistic sample data.
Usage: python init_db.py
"""
from app import app, db
from models import User, Car, Booking, Wishlist
from datetime import date, timedelta


CARS = [
    {
        "make": "BMW", "model": "M5 Competition", "year": 2024,
        "category": "Sedan", "sale_price": 142000,
        "rental_price_base": 420,
        "engine": "4.4L Twin-Turbo V8", "horsepower": 617, "torque": 750,
        "fuel_type": "Gasoline", "fuel_consumption": 11.8,
        "transmission": "Automatic", "drivetrain": "AWD",
        "seats": 5, "color": "Frozen Dark Grey",
        "mileage": 0, "stock": 3, "views": 82,
        "description": (
            "The BMW M5 Competition is the pinnacle of performance sedans. "
            "With a 4.4L twin-turbo V8 producing 617 hp, it rockets from "
            "0-100 km/h in just 3.3 seconds while offering everyday usability."
        ),
        "image_url": "https://images.unsplash.com/photo-1555215695-3004980ad54e?w=800&q=80",
    },
    {
        "make": "Mercedes-Benz", "model": "GLE 63 S AMG", "year": 2024,
        "category": "SUV", "sale_price": 178000,
        "rental_price_base": 490,
        "engine": "4.0L Biturbo V8", "horsepower": 603, "torque": 850,
        "fuel_type": "Gasoline", "fuel_consumption": 13.1,
        "transmission": "Automatic", "drivetrain": "AWD",
        "seats": 5, "color": "Obsidian Black",
        "mileage": 0, "stock": 2, "views": 65,
        "description": (
            "The AMG GLE 63 S blends SUV practicality with AMG performance. "
            "Its 4.0L biturbo V8 and 9-speed automatic deliver an exhilarating "
            "driving experience wrapped in Mercedes-Benz luxury."
        ),
        "image_url": "https://images.unsplash.com/photo-1606664515524-ed2f786a0bd6?w=800&q=80",
    },
    {
        "make": "Audi", "model": "RS7 Sportback", "year": 2024,
        "category": "Coupe", "sale_price": 131000,
        "rental_price_base": 380,
        "engine": "4.0L TFSI V8", "horsepower": 591, "torque": 800,
        "fuel_type": "Gasoline", "fuel_consumption": 11.3,
        "transmission": "Automatic", "drivetrain": "AWD",
        "seats": 5, "color": "Nardo Grey",
        "mileage": 0, "stock": 2, "views": 48,
        "description": (
            "The Audi RS7 Sportback combines stunning fastback design with "
            "blistering quattro performance. The twin-turbocharged V8 launches "
            "it to 100 km/h in 3.6 seconds with an optional 280 km/h top speed."
        ),
        "image_url": "https://images.unsplash.com/photo-1614026480209-cd9934144671?w=800&q=80",
    },
    {
        "make": "Porsche", "model": "Cayenne Turbo GT", "year": 2024,
        "category": "SUV", "sale_price": 214000,
        "rental_price_base": 560,
        "engine": "4.0L Twin-Turbo V8", "horsepower": 640, "torque": 850,
        "fuel_type": "Gasoline", "fuel_consumption": 14.7,
        "transmission": "PDK", "drivetrain": "AWD",
        "seats": 5, "color": "Jet Black Metallic",
        "mileage": 0, "stock": 1, "views": 91,
        "description": (
            "The Cayenne Turbo GT is the most powerful and dynamic Cayenne ever. "
            "Track-tuned suspension, carbon-ceramic brakes, and a 640 hp V8 "
            "make it the benchmark SUV for performance enthusiasts worldwide."
        ),
        "image_url": "https://images.unsplash.com/photo-1503376780353-7e6692767b70?w=800&q=80",
    },
    {
        "make": "Tesla", "model": "Model S Plaid", "year": 2024,
        "category": "Electric", "sale_price": 108000,
        "rental_price_base": 320,
        "engine": "Tri-Motor Electric", "horsepower": 1020, "torque": 1420,
        "fuel_type": "Electric", "fuel_consumption": 0.0,
        "transmission": "Single-Speed", "drivetrain": "AWD",
        "seats": 5, "color": "Midnight Silver",
        "mileage": 0, "stock": 4, "views": 73,
        "description": (
            "The Model S Plaid redefines performance with 1,020 hp from three "
            "electric motors. It covers 0-100 km/h in under 2.1 seconds and "
            "offers a 560 km range on a single charge."
        ),
        "image_url": "https://images.unsplash.com/photo-1560958089-b8a1929cea89?w=800&q=80",
    },
    {
        "make": "Range Rover", "model": "Sport Autobiography", "year": 2024,
        "category": "SUV", "sale_price": 162000,
        "rental_price_base": 445,
        "engine": "4.4L P530 V8", "horsepower": 530, "torque": 750,
        "fuel_type": "Gasoline", "fuel_consumption": 14.3,
        "transmission": "Automatic", "drivetrain": "AWD",
        "seats": 7, "color": "Santorini Black",
        "mileage": 0, "stock": 2, "views": 36,
        "description": (
            "The Range Rover Sport Autobiography defines luxury off-road capability. "
            "Air suspension, Terrain Response 2, and a sumptuous interior with "
            "premium Windsor leather make it the ultimate luxury adventure SUV."
        ),
        "image_url": "https://images.unsplash.com/photo-1519641471654-76ce0107ad1b?w=800&q=80",
    },
    {
        "make": "Lamborghini", "model": "Urus Performante", "year": 2024,
        "category": "SUV", "sale_price": 298000,
        "rental_price_base": 890,
        "engine": "4.0L Twin-Turbo V8", "horsepower": 666, "torque": 850,
        "fuel_type": "Gasoline", "fuel_consumption": 14.0,
        "transmission": "Automatic", "drivetrain": "AWD",
        "seats": 5, "color": "Giallo Orion",
        "mileage": 0, "stock": 1, "views": 114,
        "description": (
            "The Urus Performante is Lamborghini's sharpest SUV ever. "
            "Lightweight carbon body kit, sport-tuned chassis, and 666 hp "
            "deliver a 0-100 km/h sprint in just 3.3 seconds."
        ),
        "image_url": "https://images.unsplash.com/photo-1544636331-e26879cd4d9b?w=800&q=80",
    },
    {
        "make": "BMW", "model": "7 Series 760i", "year": 2024,
        "category": "Sedan", "sale_price": 154000,
        "rental_price_base": 410,
        "engine": "4.4L Twin-Turbo V8", "horsepower": 544, "torque": 750,
        "fuel_type": "Gasoline", "fuel_consumption": 11.5,
        "transmission": "Automatic", "drivetrain": "AWD",
        "seats": 5, "color": "Individual Frozen Cashmere",
        "mileage": 0, "stock": 2, "views": 22,
        "description": (
            "The BMW 7 Series 760i xDrive represents the future of luxury mobility. "
            "Theatre Screen, Bowers & Wilkins Diamond Surround Sound, and "
            "Level 2 autonomous driving features redefine the flagship sedan."
        ),
        "image_url": "https://images.unsplash.com/photo-1617788138017-80ad40651399?w=800&q=80",
    },
    {
        "make": "Mercedes-Benz", "model": "EQS 580", "year": 2024,
        "category": "Electric", "sale_price": 135000,
        "rental_price_base": 390,
        "engine": "Dual-Motor Electric", "horsepower": 516, "torque": 855,
        "fuel_type": "Electric", "fuel_consumption": 0.0,
        "transmission": "Single-Speed", "drivetrain": "AWD",
        "seats": 5, "color": "High-Tech Silver",
        "mileage": 0, "stock": 3, "views": 18,
        "description": (
            "The Mercedes-Benz EQS 580 is the electric S-Class. "
            "MBUX Hyperscreen spanning the full dashboard, 770 km WLTP range, "
            "and 200 kW fast charging define the pinnacle of electric luxury."
        ),
        "image_url": "https://images.unsplash.com/photo-1549317661-bd32c8ce0db2?w=800&q=80",
    },
    {
        "make": "Bentley", "model": "Bentayga Speed", "year": 2024,
        "category": "SUV", "sale_price": 284000,
        "rental_price_base": 820,
        "engine": "6.0L W12", "horsepower": 635, "torque": 900,
        "fuel_type": "Gasoline", "fuel_consumption": 15.8,
        "transmission": "Automatic", "drivetrain": "AWD",
        "seats": 5, "color": "Beluga Black",
        "mileage": 0, "stock": 1, "views": 57,
        "description": (
            "The Bentley Bentayga Speed is the world's fastest SUV from Bentley. "
            "Hand-stitched quilted leather, diamond-knurled controls, and a "
            "6.0L W12 producing 635 hp deliver unmatched craftsmanship and pace."
        ),
        "image_url": "https://images.unsplash.com/photo-1563720360172-67b8f3dce741?w=800&q=80",
    },
    {
        "make": "Audi", "model": "e-tron GT Quattro", "year": 2024,
        "category": "Electric", "sale_price": 108000,
        "rental_price_base": 310,
        "engine": "Dual-Motor Electric", "horsepower": 476, "torque": 630,
        "fuel_type": "Electric", "fuel_consumption": 0.0,
        "transmission": "2-Speed Automatic", "drivetrain": "AWD",
        "seats": 4, "color": "Kemora Grey",
        "mileage": 0, "stock": 3, "views": 8,
        "description": (
            "The Audi e-tron GT blends quattro performance with zero emissions. "
            "Charging at 270 kW, a range of 488 km, and a 0-100 km/h time "
            "of 4.1 seconds make it Audi's most compelling electric offering."
        ),
        "image_url": "https://images.unsplash.com/photo-1593941707882-a5bba14938c7?w=800&q=80",
    },
    {
        "make": "Rolls-Royce", "model": "Ghost Black Badge", "year": 2024,
        "category": "Sedan", "sale_price": 412000,
        "rental_price_base": 1200,
        "engine": "6.75L Twin-Turbo V12", "horsepower": 592, "torque": 900,
        "fuel_type": "Gasoline", "fuel_consumption": 16.9,
        "transmission": "Automatic", "drivetrain": "AWD",
        "seats": 5, "color": "Black Diamond",
        "mileage": 0, "stock": 1, "views": 143,
        "description": (
            "The Rolls-Royce Ghost Black Badge is for those who lead rather than follow. "
            "Darkened chrome details, Starlight Headliner with 1,344 fibre-optic stars, "
            "and a 6.75L V12 deliver the ultimate statement in automotive luxury."
        ),
        "image_url": "https://images.unsplash.com/photo-1631295868223-63265b40d9e4?w=800&q=80",
    },
    {
        "make": "Porsche", "model": "Panamera Turbo S", "year": 2024,
        "category": "Sedan", "sale_price": 196000,
        "rental_price_base": 530,
        "engine": "4.0L Twin-Turbo V8", "horsepower": 620, "torque": 820,
        "fuel_type": "Gasoline", "fuel_consumption": 12.4,
        "transmission": "PDK", "drivetrain": "AWD",
        "seats": 4, "color": "Crayon",
        "mileage": 0, "stock": 2, "views": 44,
        "description": (
            "The Panamera Turbo S sets the benchmark for high-performance sport sedans. "
            "Active aerodynamics, Porsche Dynamic Chassis Control, and 620 hp combine "
            "to deliver 0-100 km/h in 3.1 seconds with supercar-rivalling dynamics."
        ),
        "image_url": "https://images.unsplash.com/photo-1616422285623-13ff0162193c?w=800&q=80",
    },
    {
        "make": "Ferrari", "model": "Purosangue", "year": 2024,
        "category": "SUV", "sale_price": 398000,
        "rental_price_base": 1100,
        "engine": "6.5L Naturally Aspirated V12", "horsepower": 715, "torque": 716,
        "fuel_type": "Gasoline", "fuel_consumption": 16.2,
        "transmission": "Dual-Clutch", "drivetrain": "AWD",
        "seats": 4, "color": "Rosso Portofino",
        "mileage": 0, "stock": 1, "views": 167,
        "description": (
            "The Ferrari Purosangue is the prancing horse's first four-door, four-seat car. "
            "A naturally aspirated 6.5L V12 howling to 8,250 rpm, rear-hinged back doors, "
            "and carbon-ceramic brakes make it unlike any SUV on Earth."
        ),
        "image_url": "https://images.unsplash.com/photo-1592198084033-aade902d1aae?w=800&q=80",
    },
]


def seed():
    db.drop_all()
    db.create_all()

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
            user_id=c1.id, car_id=car_objects[2].id,
            booking_type='rental',
            start_date=today + timedelta(days=7),
            end_date=today + timedelta(days=12),
            status='approved', total_price=car_objects[2].dynamic_rental_price * 5,
            notes='Weekend trip to the mountains.'
        ),
        Booking(
            user_id=c2.id, car_id=car_objects[4].id,
            booking_type='rental',
            start_date=today + timedelta(days=1),
            end_date=today + timedelta(days=4),
            status='pending', total_price=car_objects[4].dynamic_rental_price * 3,
            notes=''
        ),
        Booking(
            user_id=c2.id, car_id=car_objects[6].id,
            booking_type='test_drive',
            start_date=today + timedelta(days=5),
            end_date=None, status='rejected', total_price=0,
            notes='No available slots on requested date.'
        ),
        Booking(
            user_id=c1.id, car_id=car_objects[9].id,
            booking_type='rental',
            start_date=today - timedelta(days=10),
            end_date=today - timedelta(days=5),
            status='completed', total_price=car_objects[9].dynamic_rental_price * 5,
            notes='Returned on time in excellent condition.'
        ),
    ]
    db.session.add_all(bookings)

    # --- Wishlists ---
    wishlists = [
        Wishlist(user_id=c1.id, car_id=car_objects[0].id),
        Wishlist(user_id=c1.id, car_id=car_objects[3].id),
        Wishlist(user_id=c1.id, car_id=car_objects[11].id),
        Wishlist(user_id=c2.id, car_id=car_objects[6].id),
        Wishlist(user_id=c2.id, car_id=car_objects[13].id),
    ]
    db.session.add_all(wishlists)

    db.session.commit()
    print("✓ Database seeded successfully.")
    print("\nDemo accounts:")
    print("  Top Manager → username: admin       | password: admin123")
    print("  Manager     → username: manager     | password: manager123")
    print("  Customer    → username: john_doe    | password: customer123")
    print("  Customer    → username: emily_clark | password: customer123")


if __name__ == '__main__':
    with app.app_context():
        seed()
