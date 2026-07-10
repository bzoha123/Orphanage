<div align="center">

# 🤝 Orphan Helping Hand

### Orphanage Management System

A full-stack Flask web application with a complete admin panel for managing orphanage operations — donations, volunteers, students, content, and community engagement.

[![Python](https://img.shields.io/badge/Python-3.12-blue.svg)](https://python.org)
[![Flask](https://img.shields.io/badge/Flask-3.0-green.svg)](https://flask.palletsprojects.com/)
[![Bootstrap](https://img.shields.io/badge/Bootstrap-5-purple.svg)](https://getbootstrap.com/)
[![License](https://img.shields.io/badge/License-Proprietary-red.svg)](#-license)

**[🌐 Live Demo](https://idaraekhudi.org/)** · **[📖 Documentation](#-installation)** · 

</div>

---

> *"Every child deserves a chance to grow, learn, and thrive."*

---

## 📑 Table of Contents

- [Overview](#-overview)
- [Features](#-features)
- [Tech Stack](#-tech-stack)
- [Project Structure](#-project-structure)
- [Installation](#-installation)
- [Admin Access](#-admin-access)
- [Configuration](#-configuration)
- [Database Models](#-database-models)
- [Security](#-security-best-practices)
- [License](#-license)
- [Contact](#-contact)

---

## 📋 Overview

**Orphan Helping Hand** is an orphanage management system that combines a public-facing website (donations, volunteer sign-ups, blog, gallery) with a password-protected admin panel where staff manage every part of the site from one place.

**Who it's for:** orphanages, charities, and non-profits that need a single system to handle student records, donations, volunteers, and public communication without juggling multiple tools.

---

## ✨ Features

<table>
<tr>
<td width="50%" valign="top">

### 👑 Admin Panel
- Password-protected admin login
- Dashboard with key statistics
- Donation tracking and reporting
- Volunteer application management
- Student records management
- Content management (blog, gallery, staff, events)

### 💰 Donation Management
- Online donation form (Stripe)
- Multiple currency support
- Donation history tracking
- Anonymous donation option
- Automated email receipts

### 🤝 Volunteer System
- Online application form
- Role-based assignments
- Admin approval workflow
- Volunteer dashboard

</td>
<td width="50%" valign="top">

### 🎓 Student Management
- Complete student profiles
- Document upload (B-Form, CNIC, etc.)
- Automatic student ID generation
- Class and status tracking
- Search and filter

### 📝 Content Management
- Dynamic blog system
- Testimonial management
- Staff directory with social links
- Event calendar
- Gallery with lightbox

### 🎬 Dynamic Video Slider
- Auto-play with smooth transitions
- End-of-video detection
- Play/Pause and Mute/Unmute controls
- Keyboard navigation

</td>
</tr>
</table>

### 🔒 Security
CSRF protection · secure password hashing (Werkzeug) · input validation & sanitization · login-protected admin routes · secure file-upload handling · HTTPS/SSL ready.

---

## 🛠️ Tech Stack

**Backend**

| Technology | Version | Purpose |
|------------|---------|---------|
| Python | 3.12 | Core language |
| Flask | 3.0 | Web framework |
| Flask-SQLAlchemy | 3.1 | ORM |
| Flask-Migrate | 4.0 | Database migrations |
| Flask-Login | 0.6 | Authentication |
| Flask-WTF | 1.2 | Forms & CSRF |
| Flask-Mail | 0.9 | Email system |
| Werkzeug | 3.0 | Security utilities |
| Stripe | 7.6 | Payment processing |

**Frontend**

HTML5 · CSS3 · Bootstrap 5 · Vanilla JavaScript · AOS (scroll animations) · Font Awesome · HTML5 Video API

**Database**

- **Development:** SQLite
- **Production:** PostgreSQL / MySQL

---

## 📁 Project Structure

```text
idaraekhudi/
├── app/
│   ├── routes/                # Route handlers (public + admin)
│   ├── templates/             # Jinja2 templates
│   │   ├── admin/            # Admin panel pages
│   │   └── ...               # Public site pages
│   ├── static/                # CSS, JS, and uploaded files
│   │   └── uploads/          # Uploaded images
│   ├── models.py              # Database models
│   └── forms.py               # WTForms definitions
├── instance/                  # SQLite database (orphanage.db)
├── config.py                  # Application configuration
├── run.py                     # Application entry point
├── requirements.txt           # Python dependencies
├── .env                        # Your real secrets (gitignored — never commit)
├── .env.example               # Template for .env (safe to commit)
├── .gitignore
└── README.md
```

---

## 🚀 Installation

### Prerequisites

- Python 3.12 or higher
- pip
- Git

### Setup

```bash
# 1. Clone the repository
git clone https://github.com/bzoha123/idaraekhudi.git
cd orphan-helping-hand

# 2. Create and activate a virtual environment
python -m venv venv

# Windows
venv\Scripts\activate
# macOS / Linux
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment variables
# Create a .env file in the project root (see the Configuration section below)

# 5. Initialize the database
flask db upgrade

# 6. Run the application
python run.py
```

Visit **http://localhost:5000** in your browser.

---

## 👑 Admin Access

> ⚠️ For security, no default admin credentials ship with the project. Create your own admin account using either method below.

### Option 1 — Flask Shell

```bash
flask shell
```

```python
from app import db
from app.models import User

admin = User(
    username='your-admin-username',
    email='your-admin-email@example.com',
    first_name='Admin',
    last_name='User',
    is_admin=True,
)
admin.set_password('your-secure-password')
db.session.add(admin)
db.session.commit()
print("✅ Admin user created successfully!")
exit()
```

### Option 2 — Setup Script

Create `setup_admin.py` in the project root:

```python
#!/usr/bin/env python
"""Interactive admin-account creation script."""
from app import create_app, db
from app.models import User


def create_admin():
    app = create_app()
    with app.app_context():
        print("\n=== Create Admin Account ===\n")
        username = input("Username: ").strip()
        email = input("Email: ").strip()
        password = input("Password (min 6 characters): ")

        if len(password) < 6:
            print("❌ Password must be at least 6 characters.")
            return

        if User.query.filter_by(username=username).first():
            print(f"❌ User '{username}' already exists.")
            return

        admin = User(
            username=username,
            email=email,
            first_name='Admin',
            last_name='User',
            is_admin=True,
        )
        admin.set_password(password)
        db.session.add(admin)
        db.session.commit()

        print(f"\n✅ Admin user '{admin.username}' created successfully!")
        print("🔗 Log in at: http://localhost:5000/login")


if __name__ == '__main__':
    create_admin()
```

Run it:

```bash
python setup_admin.py
```

### Accessing the Admin Panel

1. Log in at `http://localhost:5000/login`
2. Use your admin credentials
3. Open the admin panel at `http://localhost:5000/admin`

---

## ⚙️ Configuration

Sensitive values (secret key, Stripe keys, email password, database URL) should live in a `.env` file, **not** hardcoded in `config.py`. Set this up before pushing to GitHub.

**Step 1 — Install python-dotenv** (if not already installed):

```bash
pip install python-dotenv
```

**Step 2 — Create a `.env` file** in the project root and add your values:

```env
# Core
SECRET_KEY=your-super-secret-key-here
FLASK_ENV=development
DATABASE_URL=sqlite:///instance/app.db

# Email (Flask-Mail)
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-app-password

# Stripe
STRIPE_PUBLIC_KEY=pk_test_xxx
STRIPE_SECRET_KEY=sk_test_xxx

# reCAPTCHA (optional)
RECAPTCHA_SITE_KEY=your-site-key
RECAPTCHA_SECRET_KEY=your-secret-key
```

**Step 3 — Read the values in `config.py`** using `os.environ` instead of hardcoding:

```python
import os
from dotenv import load_dotenv

load_dotenv()  # reads the .env file

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY')
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL')
    MAIL_USERNAME = os.environ.get('MAIL_USERNAME')
    MAIL_PASSWORD = os.environ.get('MAIL_PASSWORD')
    STRIPE_PUBLIC_KEY = os.environ.get('STRIPE_PUBLIC_KEY')
    STRIPE_SECRET_KEY = os.environ.get('STRIPE_SECRET_KEY')
```

**Step 4 — Add `.env` to `.gitignore`** so your secrets are never committed:

```bash
echo ".env" >> .gitignore
```

> 🔐 **Important:** if you have already pushed hardcoded secrets to GitHub, treat them as compromised — rotate them (generate new keys/passwords), because they remain visible in your commit history even after you delete them.

---

## 📊 Database Models

| Model | Purpose |
|-------|---------|
| `User` | Admin authentication |
| `Donation` | Donation records and tracking |
| `VolunteerApplication` | Volunteer applications |
| `Student` | Student records |
| `BlogPost` | Blog content |
| `GalleryImage` | Gallery images |
| `Staff` | Staff directory |
| `Event` | Events |
| `Slider` | Hero slider content |
| `ContactMessage` | Contact-form messages |

> Adjust this list to match the models actually defined in your `models.py`.

---

## 🔐 Security Best Practices

- Set a strong, unique `SECRET_KEY` in production.
- Disable debug mode: `DEBUG = False`.
- Serve over HTTPS/SSL and enable HSTS headers.
- Implement rate limiting on login attempts (e.g. Flask-Limiter).
- Keep dependencies patched (`pip list --outdated`).
- Restrict upload file types and sizes; store uploads outside the web root where possible.

---

## 📄 License

**Proprietary and Confidential.** All rights reserved.

This software and its documentation may not be copied, distributed, or used without explicit written permission from the author.

---

## 📞 Contact

| | |
|---|---|

| 📧 Email | zohabatoolshakir@gmail.com |

---

## 🙏 Acknowledgments

- [Bootstrap 5](https://getbootstrap.com/) — responsive design
- [Flask](https://flask.palletsprojects.com/) — web framework and docs
- [Font Awesome](https://fontawesome.com/) — icons
- [AOS](https://michalsnik.github.io/aos/) — scroll animations
- [Stripe](https://stripe.com/) — payment processing

---

<div align="center">

Built with ❤️ for orphaned children worldwide.

*"Every child deserves a chance to grow, learn, and thrive."*

</div>
