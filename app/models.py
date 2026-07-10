from datetime import datetime
from flask import url_for
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from app import db, login_manager
from datetime import datetime
@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    first_name = db.Column(db.String(50))
    last_name = db.Column(db.String(50))
    phone = db.Column(db.String(20))
    is_active = db.Column(db.Boolean, default=True)
    is_admin = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
        
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def __repr__(self):
        return f'<User {self.username}>'

class Donation(db.Model):
    __tablename__ = 'donations'
    
    id = db.Column(db.Integer, primary_key=True)
    amount = db.Column(db.Float, nullable=False)
    currency = db.Column(db.String(3), default='USD')
    status = db.Column(db.String(20), default='pending')
    is_anonymous = db.Column(db.Boolean, default=False)
    message = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    
    donor = db.relationship('User', backref='donations')

class VolunteerApplication(db.Model):
    __tablename__ = 'volunteer_applications'
    
    id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(50))
    last_name = db.Column(db.String(50))
    email = db.Column(db.String(120))
    phone = db.Column(db.String(20))
    cnic = db.Column(db.String(50))  # NEW: CNIC Number
    role = db.Column(db.String(50), nullable=False)
    experience = db.Column(db.Text)
    availability = db.Column(db.String(100))
    skills = db.Column(db.Text)
    message = db.Column(db.Text)
    status = db.Column(db.String(20), default='pending')
    joining_date = db.Column(db.Date)  # NEW: Joining Date (when approved)
    salary = db.Column(db.Float, default=0)  # NEW: Salary
    applied_at = db.Column(db.DateTime, default=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    
    applicant = db.relationship('User', backref='volunteer_apps')
class BlogPost(db.Model):
    __tablename__ = 'blog_posts'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    excerpt = db.Column(db.String(300))
    author = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

# In app/models.py
# In app/models.py

class GalleryImage(db.Model):
    __tablename__ = 'gallery_images'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=True)
    image = db.Column(db.String(500), nullable=True)  # For uploaded files
    image_url = db.Column(db.String(1000), nullable=True)  # For external URLs
    image_link = db.Column(db.String(500), nullable=True)  # Clickable link
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    @property
    def image_src(self):
        """Returns the correct image source whether it's uploaded or from URL"""
        if self.image_url:
            return self.image_url
        elif self.image:
            return url_for('static', filename=f'uploads/{self.image}')
        return url_for('static', filename='uploads/placeholder.jpg')
    
    def __repr__(self):
        return f'<GalleryImage {self.title or self.id}>'
class Staff(db.Model):
    __tablename__ = 'staff'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    position = db.Column(db.String(100))
    bio = db.Column(db.Text)
    image = db.Column(db.String(200))  # Required size: 400x400
    email = db.Column(db.String(120))
    twitter = db.Column(db.String(200))  # Add this
    facebook = db.Column(db.String(200))  # Add this
    instagram = db.Column(db.String(200))  # Add this
    order = db.Column(db.Integer, default=0)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Testimonial(db.Model):
    __tablename__ = 'testimonials'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    role = db.Column(db.String(100))
    content = db.Column(db.Text, nullable=False)
    rating = db.Column(db.Integer, default=5)
    image = db.Column(db.String(200))  # Required size: 200x200
    is_approved = db.Column(db.Boolean, default=False)
    order = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)



class ContactMessage(db.Model):
    __tablename__ = 'contact_messages'

    id         = db.Column(db.Integer, primary_key=True)
    name       = db.Column(db.String(100), nullable=False)
    email      = db.Column(db.String(120), nullable=False)
    subject    = db.Column(db.String(200), nullable=False)
    message    = db.Column(db.Text, nullable=False)
    is_read    = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<ContactMessage {self.name} - {self.subject}>'
class Event(db.Model):
    __tablename__ = 'events'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    date = db.Column(db.DateTime)
    location = db.Column(db.String(200))
    image = db.Column(db.String(200))  # Required size: 800x600
    max_participants = db.Column(db.Integer)
    current_participants = db.Column(db.Integer, default=0)
    is_upcoming = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Newsletter(db.Model):
    __tablename__ = 'newsletter'
    
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    is_subscribed = db.Column(db.Boolean, default=True)
    subscribed_at = db.Column(db.DateTime, default=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)

class Slider(db.Model):
    __tablename__ = 'sliders'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    subtitle = db.Column(db.String(300))
    button_text = db.Column(db.String(50), default='Learn More')
    button_link = db.Column(db.String(200), default='/donate')
    image_url = db.Column(db.String(500))
    video_url = db.Column(db.String(500))
    media_type = db.Column(db.String(20), default='image')
    order = db.Column(db.Integer, default=0)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
# In app/models.py

class ProjectSection(db.Model):
    __tablename__ = 'project_sections'
    
    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(db.Integer, db.ForeignKey('projects.id'), nullable=False)
    section_type = db.Column(db.String(20), nullable=False)
    image = db.Column(db.String(500))
    image_caption = db.Column(db.String(300))
    title = db.Column(db.String(300))
    content = db.Column(db.Text)
    order = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<ProjectSection {self.section_type} #{self.order}>'
    
class Project(db.Model):
    __tablename__ = 'projects'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    subtitle = db.Column(db.String(500))
    description = db.Column(db.Text)
    banner_image = db.Column(db.String(500))
    image = db.Column(db.String(200))
    status = db.Column(db.String(50), default='active')
    icon = db.Column(db.String(100), default='fas fa-hands-helping')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    sections = db.relationship('ProjectSection', backref='project', lazy='dynamic',
                               order_by='ProjectSection.order', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Project {self.title}>'
    
class Page(db.Model):
    __tablename__ = 'pages'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)  # donate, about, contact, volunteer
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    meta_description = db.Column(db.String(300))
    is_active = db.Column(db.Boolean, default=True)
    order = db.Column(db.Integer, default=0)
    show_in_menu = db.Column(db.Boolean, default=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class PageSection(db.Model):
    __tablename__ = 'page_sections'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)
    title = db.Column(db.String(100))
    is_active = db.Column(db.Boolean, default=True)
    order = db.Column(db.Integer, default=0)
    # created_at = db.Column(db.DateTime, default=datetime.utcnow)  # Comment this out temporarily


class Student(db.Model):
    __tablename__ = 'students'
    
    id = db.Column(db.Integer, primary_key=True)
    
    # Basic Information
    student_id = db.Column(db.String(50), unique=True, nullable=False)
    b_form_id = db.Column(db.String(50))
    full_name = db.Column(db.String(200), nullable=False)
    gender = db.Column(db.String(10))
    date_of_birth = db.Column(db.Date)
    address = db.Column(db.Text)
    
    # Father Information
    father_name = db.Column(db.String(200))
    father_cnic = db.Column(db.String(20))
    father_death_date = db.Column(db.Date)
    
    # Mother Information
    mother_name = db.Column(db.String(200))
    mother_cnic = db.Column(db.String(20))
    mother_status = db.Column(db.String(20))
    
    # Guardian Information
    guardian_name = db.Column(db.String(200))
    guardian_cnic = db.Column(db.String(20))
    guardian_contact = db.Column(db.String(20))
    
    # Admission Details
    admission_date = db.Column(db.Date)
    joining_date = db.Column(db.Date)  # NEW: Student Joining Date
    class_at_joining = db.Column(db.String(50))  # NEW: Class at time of joining
    current_class = db.Column(db.String(50))  # NEW: Current Class
    subjects = db.Column(db.Text)  # NEW: Subjects (comma separated)
    blood_group = db.Column(db.String(10))
    
    # Reference Information
    reference_person = db.Column(db.String(200))
    reference_cnic = db.Column(db.String(20))
    referrer_contact = db.Column(db.String(20))
    
    # Status
    is_khudi_school_student = db.Column(db.Boolean, default=False)
    current_status = db.Column(db.String(20), default='Active')
    notes = db.Column(db.Text)
    
    # Documents
    picture = db.Column(db.String(200))
    mother_cnic_doc = db.Column(db.String(200))  # legacy: individual document, kept for old records
    b_form_doc = db.Column(db.String(200))       # legacy: individual document, kept for old records
    death_certificate = db.Column(db.String(200))  # legacy: individual document, kept for old records
    affidavit = db.Column(db.String(200))         # legacy: individual document, kept for old records
    documents_pdf = db.Column(db.String(200))     # single combined PDF of all required documents
    documents_checklist = db.Column(db.Text)      # comma-separated keys of checklist items marked as included
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Expense(db.Model):
    __tablename__ = 'expenses'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    category = db.Column(db.String(100), nullable=False, default='General')
    paid_by = db.Column(db.String(150), nullable=False)
    market = db.Column(db.String(200), nullable=False)
    bill_number = db.Column(db.String(100), nullable=False)
    project_name = db.Column(db.String(200), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    expense_date = db.Column(db.Date, nullable=False, default=lambda: datetime.utcnow().date())
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)