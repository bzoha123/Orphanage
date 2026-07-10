import os
from datetime import timedelta
from dotenv import load_dotenv

# Load environment variables from a local .env file (if present).
# In production, real values come from the host's environment instead.
load_dotenv()

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    # reCAPTCHA Keys
    RECAPTCHA_SITE_KEY = os.environ.get('RECAPTCHA_SITE_KEY') or 'your-recaptcha-site-key'
    RECAPTCHA_SECRET_KEY = os.environ.get('RECAPTCHA_SECRET_KEY') or 'your-recaptcha-secret-key'

    # Security
    # Falls back to an obviously-insecure key for local dev only.
    # ALWAYS set a real SECRET_KEY in your .env / production environment.
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-only-insecure-change-me'

    # Database (IMPORTANT: uses instance/orphanage.db)
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or (
        'sqlite:///' + os.path.join(BASE_DIR, 'instance', 'orphanage.db')
    )

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Session
    PERMANENT_SESSION_LIFETIME = timedelta(days=7)

    # Mail
    MAIL_SERVER = os.environ.get('MAIL_SERVER') or 'smtp.gmail.com'
    MAIL_PORT = int(os.environ.get('MAIL_PORT') or 587)
    MAIL_USE_TLS = os.environ.get('MAIL_USE_TLS', 'True').lower() in ('true', '1', 'yes')
    MAIL_USE_SSL = os.environ.get('MAIL_USE_SSL', 'False').lower() in ('true', '1', 'yes')

    MAIL_USERNAME = os.environ.get('MAIL_USERNAME')
    MAIL_PASSWORD = os.environ.get('MAIL_PASSWORD')

    # Uploads
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'app', 'static', 'uploads')
    # MAX_CONTENT_LENGTH removed - no upload size limit