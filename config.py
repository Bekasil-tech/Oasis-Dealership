import os
from datetime import timedelta

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'oasis-dealership-secret-key-2024')
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        'DATABASE_URL',
        'sqlite:///' + os.path.join(BASE_DIR, 'oasis.db')
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    WTF_CSRF_ENABLED = True
    PERMANENT_SESSION_LIFETIME = timedelta(hours=24)

    # Dynamic Pricing thresholds
    DEMAND_TIER_LOW = 10       # views < 10  → base price
    DEMAND_TIER_MED = 30       # views 10-30 → +7%
    DEMAND_TIER_HIGH = 70      # views 30-70 → +10%
                               # views > 70  → +15%

    DEMAND_MULTIPLIER_LOW = 1.00
    DEMAND_MULTIPLIER_MED = 1.07
    DEMAND_MULTIPLIER_HIGH = 1.10
    DEMAND_MULTIPLIER_PEAK = 1.15
