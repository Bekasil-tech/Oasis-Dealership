from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()


class User(UserMixin, db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), nullable=False, default='customer')
    # roles: customer | manager | top_manager
    first_name = db.Column(db.String(64), nullable=False, default='')
    last_name = db.Column(db.String(64), nullable=False, default='')
    phone = db.Column(db.String(20), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    bookings = db.relationship('Booking', backref='customer', lazy='dynamic',
                               foreign_keys='Booking.user_id')
    wishlist_items = db.relationship('Wishlist', backref='user', lazy='dynamic',
                                     cascade='all, delete-orphan')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    @property
    def full_name(self):
        return f'{self.first_name} {self.last_name}'.strip() or self.username

    def is_customer(self):
        return self.role == 'customer'

    def is_manager(self):
        return self.role in ('manager', 'top_manager')

    def is_top_manager(self):
        return self.role == 'top_manager'

    def __repr__(self):
        return f'<User {self.username} [{self.role}]>'


class Car(db.Model):
    __tablename__ = 'cars'

    id = db.Column(db.Integer, primary_key=True)
    make = db.Column(db.String(64), nullable=False)
    model = db.Column(db.String(64), nullable=False)
    year = db.Column(db.Integer, nullable=False)
    category = db.Column(db.String(32), nullable=False)
    # categories: Sedan, SUV, Coupe, Convertible, Truck, Van, Electric

    # Pricing
    sale_price = db.Column(db.Float, nullable=False)
    rental_price_base = db.Column(db.Float, nullable=False)  # per day

    # Specs
    engine = db.Column(db.String(64), nullable=False)
    horsepower = db.Column(db.Integer, nullable=False)
    torque = db.Column(db.Integer, nullable=True)            # Nm
    fuel_type = db.Column(db.String(32), nullable=False)
    fuel_consumption = db.Column(db.Float, nullable=True)   # L/100km
    transmission = db.Column(db.String(32), nullable=False)
    drivetrain = db.Column(db.String(16), nullable=True)    # FWD/RWD/AWD
    seats = db.Column(db.Integer, nullable=False)
    color = db.Column(db.String(32), nullable=False)
    mileage = db.Column(db.Integer, nullable=False, default=0)  # km
    stock = db.Column(db.Integer, nullable=False, default=1)
    description = db.Column(db.Text, nullable=True)
    image_url = db.Column(db.String(255), nullable=True)

    # Demand tracking
    views = db.Column(db.Integer, default=0, nullable=False)

    is_available = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow,
                           onupdate=datetime.utcnow)

    bookings = db.relationship('Booking', backref='car', lazy='dynamic',
                               cascade='all, delete-orphan')
    wishlist_items = db.relationship('Wishlist', backref='car', lazy='dynamic',
                                     cascade='all, delete-orphan')

    @property
    def display_name(self):
        return f'{self.year} {self.make} {self.model}'

    @property
    def demand_level(self):
        """Returns demand tier label based on view count."""
        if self.views < 10:
            return 'Low'
        elif self.views < 30:
            return 'Medium'
        elif self.views < 70:
            return 'High'
        return 'Peak'

    @property
    def demand_badge_class(self):
        mapping = {
            'Low': 'success',
            'Medium': 'warning',
            'High': 'danger',
            'Peak': 'dark',
        }
        return mapping.get(self.demand_level, 'secondary')

    @property
    def dynamic_rental_price(self):
        """Rental price adjusted for current demand."""
        if self.views < 10:
            return round(self.rental_price_base * 1.00, 2)
        elif self.views < 30:
            return round(self.rental_price_base * 1.07, 2)
        elif self.views < 70:
            return round(self.rental_price_base * 1.10, 2)
        return round(self.rental_price_base * 1.15, 2)

    @property
    def demand_surcharge_pct(self):
        if self.views < 10:
            return 0
        elif self.views < 30:
            return 7
        elif self.views < 70:
            return 10
        return 15

    def __repr__(self):
        return f'<Car {self.display_name}>'


class Booking(db.Model):
    __tablename__ = 'bookings'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    car_id = db.Column(db.Integer, db.ForeignKey('cars.id'), nullable=False)
    booking_type = db.Column(db.String(20), nullable=False)
    # types: test_drive | rental | purchase

    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=True)   # None for test_drive
    status = db.Column(db.String(20), nullable=False, default='pending')
    # statuses: pending | approved | rejected | completed | cancelled

    total_price = db.Column(db.Float, nullable=True)
    notes = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow,
                           onupdate=datetime.utcnow)
    reviewed_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)

    reviewer = db.relationship('User', foreign_keys=[reviewed_by])

    @property
    def duration_days(self):
        if self.end_date and self.start_date:
            return (self.end_date - self.start_date).days or 1
        return 1

    @property
    def status_badge_class(self):
        mapping = {
            'pending': 'warning',
            'approved': 'success',
            'rejected': 'danger',
            'completed': 'info',
            'cancelled': 'secondary',
        }
        return mapping.get(self.status, 'secondary')

    def __repr__(self):
        return f'<Booking #{self.id} {self.booking_type} {self.status}>'


class Wishlist(db.Model):
    __tablename__ = 'wishlists'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    car_id = db.Column(db.Integer, db.ForeignKey('cars.id'), nullable=False)
    added_at = db.Column(db.DateTime, default=datetime.utcnow)

    __table_args__ = (
        db.UniqueConstraint('user_id', 'car_id', name='uq_user_car_wishlist'),
    )

    def __repr__(self):
        return f'<Wishlist user={self.user_id} car={self.car_id}>'
