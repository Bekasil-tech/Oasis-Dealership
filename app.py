from flask import (Flask, render_template, redirect, url_for, flash,
                   request, session, abort, jsonify)
from flask_login import (LoginManager, login_user, logout_user,
                         login_required, current_user)
from functools import wraps
from datetime import date, datetime

from config import Config
from models import db, User, Car, Booking, Wishlist

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)

login_manager = LoginManager(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Please log in to access this page.'
login_manager.login_message_category = 'warning'


# ---------------------------------------------------------------------------
# Role decorators
# ---------------------------------------------------------------------------

def manager_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_manager():
            abort(403)
        return f(*args, **kwargs)
    return decorated


def top_manager_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_top_manager():
            abort(403)
        return f(*args, **kwargs)
    return decorated


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


# ---------------------------------------------------------------------------
# Context processors
# ---------------------------------------------------------------------------

@app.context_processor
def inject_globals():
    wishlist_ids = set()
    compare_ids = session.get('compare', [])
    if current_user.is_authenticated and current_user.is_customer():
        wishlist_ids = {
            w.car_id for w in
            Wishlist.query.filter_by(user_id=current_user.id).all()
        }
    return {
        'wishlist_ids': wishlist_ids,
        'compare_ids': compare_ids,
        'now': datetime.utcnow(),
    }


# ---------------------------------------------------------------------------
# Error handlers
# ---------------------------------------------------------------------------

@app.errorhandler(403)
def forbidden(e):
    return render_template('errors/403.html'), 403


@app.errorhandler(404)
def not_found(e):
    return render_template('errors/404.html'), 404


# ---------------------------------------------------------------------------
# Public / Auth routes
# ---------------------------------------------------------------------------

@app.route('/')
def index():
    featured = (Car.query
                .filter_by(is_available=True)
                .order_by(Car.views.desc())
                .limit(6).all())
    stats = {
        'total_cars': Car.query.filter_by(is_available=True).count(),
        'total_bookings': Booking.query.count(),
        'categories': db.session.query(Car.category)
                                .distinct().count(),
    }
    return render_template('index.html', featured=featured, stats=stats)


@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('index'))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip().lower()
        first_name = request.form.get('first_name', '').strip()
        last_name = request.form.get('last_name', '').strip()
        phone = request.form.get('phone', '').strip()
        password = request.form.get('password', '')
        confirm = request.form.get('confirm_password', '')

        errors = []
        if not username or len(username) < 3:
            errors.append('Username must be at least 3 characters.')
        if User.query.filter_by(username=username).first():
            errors.append('Username already taken.')
        if not email or '@' not in email:
            errors.append('Valid email is required.')
        if User.query.filter_by(email=email).first():
            errors.append('Email already registered.')
        if len(password) < 6:
            errors.append('Password must be at least 6 characters.')
        if password != confirm:
            errors.append('Passwords do not match.')

        if errors:
            for e in errors:
                flash(e, 'danger')
            return render_template('auth/register.html',
                                   form_data=request.form)

        user = User(username=username, email=email, first_name=first_name,
                    last_name=last_name, phone=phone, role='customer')
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        flash('Account created! Please log in.', 'success')
        return redirect(url_for('login'))

    return render_template('auth/register.html', form_data={})


@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        remember = bool(request.form.get('remember'))

        user = User.query.filter_by(username=username).first()
        if user and user.check_password(password):
            login_user(user, remember=remember)
            flash(f'Welcome back, {user.first_name or user.username}!', 'success')
            nxt = request.args.get('next')
            if nxt and nxt.startswith('/'):
                return redirect(nxt)
            if user.is_top_manager():
                return redirect(url_for('top_manager_dashboard'))
            if user.is_manager():
                return redirect(url_for('manager_dashboard'))
            return redirect(url_for('index'))
        flash('Invalid username or password.', 'danger')

    return render_template('auth/login.html')


@app.route('/logout', methods=['GET', 'POST'])
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('index'))


# ---------------------------------------------------------------------------
# Car Catalog
# ---------------------------------------------------------------------------

@app.route('/cars')
def cars():
    query = Car.query.filter_by(is_available=True)

    search = request.args.get('search', '').strip()
    category = request.args.get('category', '')
    fuel = request.args.get('fuel', '')
    transmission = request.args.get('transmission', '')
    min_price = request.args.get('min_price', type=float)
    max_price = request.args.get('max_price', type=float)
    sort = request.args.get('sort', 'views_desc')

    if search:
        like = f'%{search}%'
        query = query.filter(
            db.or_(Car.make.ilike(like), Car.model.ilike(like),
                   Car.description.ilike(like))
        )
    if category:
        query = query.filter_by(category=category)
    if fuel:
        query = query.filter_by(fuel_type=fuel)
    if transmission:
        query = query.filter_by(transmission=transmission)
    if min_price is not None:
        query = query.filter(Car.sale_price >= min_price)
    if max_price is not None:
        query = query.filter(Car.sale_price <= max_price)

    sort_map = {
        'price_asc': Car.sale_price.asc(),
        'price_desc': Car.sale_price.desc(),
        'year_desc': Car.year.desc(),
        'hp_desc': Car.horsepower.desc(),
        'views_desc': Car.views.desc(),
    }
    query = query.order_by(sort_map.get(sort, Car.views.desc()))

    all_cars = query.all()

    categories = [r[0] for r in db.session.query(Car.category).distinct().all()]
    fuels = [r[0] for r in db.session.query(Car.fuel_type).distinct().all()]
    transmissions = [r[0] for r in db.session.query(Car.transmission).distinct().all()]

    return render_template('cars/catalog.html',
                           cars=all_cars,
                           categories=categories,
                           fuels=fuels,
                           transmissions=transmissions,
                           search=search,
                           selected_category=category,
                           selected_fuel=fuel,
                           selected_transmission=transmission,
                           min_price=min_price,
                           max_price=max_price,
                           sort=sort)


@app.route('/cars/<int:car_id>')
def car_detail(car_id):
    car = Car.query.get_or_404(car_id)

    # Increment view count
    car.views += 1
    db.session.commit()

    in_wishlist = False
    if current_user.is_authenticated and current_user.is_customer():
        in_wishlist = Wishlist.query.filter_by(
            user_id=current_user.id, car_id=car_id).first() is not None

    similar = (Car.query
               .filter(Car.category == car.category, Car.id != car.id,
                       Car.is_available == True)
               .limit(3).all())

    return render_template('cars/car_detail.html', car=car,
                           in_wishlist=in_wishlist, similar=similar)


# ---------------------------------------------------------------------------
# Comparison
# ---------------------------------------------------------------------------

@app.route('/compare')
def compare():
    compare_ids = session.get('compare', [])
    cars = Car.query.filter(Car.id.in_(compare_ids)).all() if compare_ids else []
    return render_template('cars/compare.html', cars=cars)


@app.route('/compare/add/<int:car_id>', methods=['POST'])
def compare_add(car_id):
    Car.query.get_or_404(car_id)
    compare = session.get('compare', [])
    if car_id not in compare:
        if len(compare) >= 2:
            flash('You can compare up to 2 cars at a time. Remove one first.', 'warning')
        else:
            compare.append(car_id)
            session['compare'] = compare
            flash('Car added to comparison.', 'success')
    else:
        flash('Car is already in comparison.', 'info')
    return redirect(request.referrer or url_for('cars'))


@app.route('/compare/remove/<int:car_id>', methods=['POST'])
def compare_remove(car_id):
    compare = session.get('compare', [])
    if car_id in compare:
        compare.remove(car_id)
        session['compare'] = compare
    return redirect(request.referrer or url_for('compare'))


@app.route('/compare/clear', methods=['POST'])
def compare_clear():
    session['compare'] = []
    flash('Comparison cleared.', 'info')
    return redirect(url_for('compare'))


# ---------------------------------------------------------------------------
# Wishlist (Customer)
# ---------------------------------------------------------------------------

@app.route('/wishlist')
@login_required
def wishlist():
    if not current_user.is_customer():
        abort(403)
    items = (Wishlist.query
             .filter_by(user_id=current_user.id)
             .order_by(Wishlist.added_at.desc()).all())
    return render_template('customer/wishlist.html', items=items)


@app.route('/wishlist/add/<int:car_id>', methods=['POST'])
@login_required
def wishlist_add(car_id):
    if not current_user.is_customer():
        abort(403)
    Car.query.get_or_404(car_id)
    existing = Wishlist.query.filter_by(
        user_id=current_user.id, car_id=car_id).first()
    if not existing:
        db.session.add(Wishlist(user_id=current_user.id, car_id=car_id))
        db.session.commit()
        flash('Added to your wishlist!', 'success')
    else:
        flash('Already in your wishlist.', 'info')
    return redirect(request.referrer or url_for('cars'))


@app.route('/wishlist/remove/<int:car_id>', methods=['POST'])
@login_required
def wishlist_remove(car_id):
    if not current_user.is_customer():
        abort(403)
    item = Wishlist.query.filter_by(
        user_id=current_user.id, car_id=car_id).first()
    if item:
        db.session.delete(item)
        db.session.commit()
        flash('Removed from wishlist.', 'info')
    return redirect(request.referrer or url_for('wishlist'))


# ---------------------------------------------------------------------------
# Bookings (Customer)
# ---------------------------------------------------------------------------

@app.route('/book/<int:car_id>', methods=['GET', 'POST'])
@login_required
def book_car(car_id):
    if not current_user.is_customer():
        abort(403)
    car = Car.query.get_or_404(car_id)
    if not car.is_available or car.stock < 1:
        flash('This car is currently not available for booking.', 'warning')
        return redirect(url_for('car_detail', car_id=car_id))

    if request.method == 'POST':
        booking_type = request.form.get('booking_type')
        start_date_str = request.form.get('start_date')
        end_date_str = request.form.get('end_date', '')
        notes = request.form.get('notes', '').strip()

        if booking_type not in ('test_drive', 'rental'):
            flash('Invalid booking type.', 'danger')
            return redirect(url_for('book_car', car_id=car_id))

        try:
            start_date = date.fromisoformat(start_date_str)
        except (ValueError, TypeError):
            flash('Invalid start date.', 'danger')
            return redirect(url_for('book_car', car_id=car_id))

        if start_date < date.today():
            flash('Start date cannot be in the past.', 'danger')
            return redirect(url_for('book_car', car_id=car_id))

        end_date = None
        total_price = 0.0

        if booking_type == 'rental':
            try:
                end_date = date.fromisoformat(end_date_str)
            except (ValueError, TypeError):
                flash('Invalid end date for rental.', 'danger')
                return redirect(url_for('book_car', car_id=car_id))

            if end_date <= start_date:
                flash('End date must be after start date.', 'danger')
                return redirect(url_for('book_car', car_id=car_id))

            days = (end_date - start_date).days
            total_price = round(car.dynamic_rental_price * days, 2)

        booking = Booking(
            user_id=current_user.id, car_id=car_id,
            booking_type=booking_type, start_date=start_date,
            end_date=end_date, status='pending',
            total_price=total_price, notes=notes
        )
        db.session.add(booking)
        db.session.commit()
        flash('Booking submitted successfully! Awaiting manager approval.', 'success')
        return redirect(url_for('my_bookings'))

    return render_template('customer/booking_form.html', car=car,
                           min_date=date.today().isoformat())


@app.route('/my-bookings')
@login_required
def my_bookings():
    if not current_user.is_customer():
        abort(403)
    bookings = (Booking.query
                .filter_by(user_id=current_user.id)
                .order_by(Booking.created_at.desc()).all())
    return render_template('customer/my_bookings.html', bookings=bookings)


@app.route('/booking/<int:booking_id>/cancel', methods=['POST'])
@login_required
def cancel_booking(booking_id):
    if not current_user.is_customer():
        abort(403)
    booking = Booking.query.get_or_404(booking_id)
    if booking.user_id != current_user.id:
        abort(403)
    if booking.status not in ('pending',):
        flash('Only pending bookings can be cancelled.', 'warning')
    else:
        booking.status = 'cancelled'
        db.session.commit()
        flash('Booking cancelled.', 'info')
    return redirect(url_for('my_bookings'))


# ---------------------------------------------------------------------------
# Manager routes
# ---------------------------------------------------------------------------

@app.route('/manager')
@login_required
@manager_required
def manager_dashboard():
    pending = Booking.query.filter_by(status='pending').count()
    approved = Booking.query.filter_by(status='approved').count()
    total = Booking.query.count()
    recent = (Booking.query
              .order_by(Booking.created_at.desc())
              .limit(8).all())
    return render_template('manager/dashboard.html',
                           pending=pending, approved=approved,
                           total=total, recent=recent)


@app.route('/manager/bookings')
@login_required
@manager_required
def manager_bookings():
    status_filter = request.args.get('status', '')
    q = Booking.query
    if status_filter:
        q = q.filter_by(status=status_filter)
    bookings = q.order_by(Booking.created_at.desc()).all()
    return render_template('manager/bookings.html',
                           bookings=bookings, status_filter=status_filter)


@app.route('/manager/booking/<int:booking_id>/approve', methods=['POST'])
@login_required
@manager_required
def approve_booking(booking_id):
    booking = Booking.query.get_or_404(booking_id)
    if booking.status != 'pending':
        flash('Only pending bookings can be approved.', 'warning')
    else:
        booking.status = 'approved'
        booking.reviewed_by = current_user.id
        if booking.booking_type == 'rental' and booking.car.stock > 0:
            booking.car.stock -= 1
        db.session.commit()
        flash(f'Booking #{booking_id} approved.', 'success')
    return redirect(url_for('manager_bookings'))


@app.route('/manager/booking/<int:booking_id>/reject', methods=['POST'])
@login_required
@manager_required
def reject_booking(booking_id):
    booking = Booking.query.get_or_404(booking_id)
    if booking.status != 'pending':
        flash('Only pending bookings can be rejected.', 'warning')
    else:
        booking.status = 'rejected'
        booking.reviewed_by = current_user.id
        db.session.commit()
        flash(f'Booking #{booking_id} rejected.', 'info')
    return redirect(url_for('manager_bookings'))


@app.route('/manager/cars')
@login_required
@manager_required
def manager_cars():
    all_cars = Car.query.order_by(Car.make).all()
    return render_template('manager/cars.html', cars=all_cars)


@app.route('/manager/car/<int:car_id>/edit', methods=['GET', 'POST'])
@login_required
@manager_required
def edit_car(car_id):
    car = Car.query.get_or_404(car_id)

    if request.method == 'POST':
        car.sale_price = float(request.form.get('sale_price', car.sale_price))
        car.rental_price_base = float(request.form.get('rental_price_base',
                                                        car.rental_price_base))
        car.stock = int(request.form.get('stock', car.stock))
        car.color = request.form.get('color', car.color)
        car.description = request.form.get('description', car.description)
        car.is_available = 'is_available' in request.form
        car.image_url = request.form.get('image_url', car.image_url)
        db.session.commit()
        flash(f'{car.display_name} updated successfully.', 'success')
        return redirect(url_for('manager_cars'))

    return render_template('manager/edit_car.html', car=car)


# ---------------------------------------------------------------------------
# Top Manager routes
# ---------------------------------------------------------------------------

@app.route('/top-manager')
@login_required
@top_manager_required
def top_manager_dashboard():
    stats = {
        'total_cars': Car.query.count(),
        'available_cars': Car.query.filter_by(is_available=True).count(),
        'total_bookings': Booking.query.count(),
        'pending_bookings': Booking.query.filter_by(status='pending').count(),
        'total_users': User.query.filter_by(role='customer').count(),
        'total_revenue': db.session.query(
            db.func.coalesce(db.func.sum(Booking.total_price), 0)
        ).filter(Booking.status.in_(['approved', 'completed'])).scalar(),
    }
    return render_template('top_manager/dashboard.html', stats=stats)


@app.route('/top-manager/cars/add', methods=['GET', 'POST'])
@login_required
@top_manager_required
def add_car():
    if request.method == 'POST':
        try:
            car = Car(
                make=request.form['make'].strip(),
                model=request.form['model'].strip(),
                year=int(request.form['year']),
                category=request.form['category'],
                sale_price=float(request.form['sale_price']),
                rental_price_base=float(request.form['rental_price_base']),
                engine=request.form['engine'].strip(),
                horsepower=int(request.form['horsepower']),
                torque=int(request.form.get('torque') or 0) or None,
                fuel_type=request.form['fuel_type'],
                fuel_consumption=float(request.form.get('fuel_consumption') or 0) or None,
                transmission=request.form['transmission'],
                drivetrain=request.form.get('drivetrain', ''),
                seats=int(request.form['seats']),
                color=request.form['color'].strip(),
                mileage=int(request.form.get('mileage') or 0),
                stock=int(request.form['stock']),
                description=request.form.get('description', '').strip(),
                image_url=request.form.get('image_url', '').strip() or None,
                is_available=True,
            )
            db.session.add(car)
            db.session.commit()
            flash(f'{car.display_name} added to inventory.', 'success')
            return redirect(url_for('top_manager_cars'))
        except (ValueError, KeyError) as e:
            flash(f'Error adding car: {e}', 'danger')

    return render_template('top_manager/add_car.html')


@app.route('/top-manager/cars')
@login_required
@top_manager_required
def top_manager_cars():
    all_cars = Car.query.order_by(Car.make).all()
    return render_template('top_manager/cars.html', cars=all_cars)


@app.route('/top-manager/car/<int:car_id>/delete', methods=['POST'])
@login_required
@top_manager_required
def delete_car(car_id):
    car = Car.query.get_or_404(car_id)
    name = car.display_name
    db.session.delete(car)
    db.session.commit()
    flash(f'{name} has been removed from inventory.', 'success')
    return redirect(url_for('top_manager_cars'))


@app.route('/top-manager/reports')
@login_required
@top_manager_required
def reports():
    type_stats = db.session.query(
        Booking.booking_type,
        db.func.count(Booking.id).label('count')
    ).group_by(Booking.booking_type).all()

    status_stats = db.session.query(
        Booking.status,
        db.func.count(Booking.id).label('count')
    ).group_by(Booking.status).all()

    popular_cars = db.session.query(
        Car,
        db.func.count(Booking.id).label('booking_count')
    ).join(Booking, Car.id == Booking.car_id, isouter=True)\
     .group_by(Car.id)\
     .order_by(db.func.count(Booking.id).desc())\
     .limit(8).all()

    most_viewed = Car.query.order_by(Car.views.desc()).limit(8).all()

    total_revenue = db.session.query(
        db.func.coalesce(db.func.sum(Booking.total_price), 0)
    ).filter(Booking.status.in_(['approved', 'completed'])).scalar()

    revenue_by_type = db.session.query(
        Booking.booking_type,
        db.func.coalesce(db.func.sum(Booking.total_price), 0).label('revenue')
    ).filter(Booking.status.in_(['approved', 'completed']))\
     .group_by(Booking.booking_type).all()

    return render_template('top_manager/reports.html',
                           type_stats=type_stats,
                           status_stats=status_stats,
                           popular_cars=popular_cars,
                           most_viewed=most_viewed,
                           total_revenue=total_revenue,
                           revenue_by_type=revenue_by_type)


# ---------------------------------------------------------------------------
# API helpers (AJAX)
# ---------------------------------------------------------------------------

@app.route('/api/car/<int:car_id>/demand')
def api_demand(car_id):
    car = Car.query.get_or_404(car_id)
    return jsonify({
        'views': car.views,
        'demand_level': car.demand_level,
        'dynamic_price': car.dynamic_rental_price,
        'surcharge_pct': car.demand_surcharge_pct,
    })


# ---------------------------------------------------------------------------
# Entry point — auto-initialises DB on first run
# ---------------------------------------------------------------------------

if __name__ == '__main__':
    with app.app_context():
        from init_db import init_if_needed
        init_if_needed()
    app.run(debug=True, host='0.0.0.0', port=5000)
