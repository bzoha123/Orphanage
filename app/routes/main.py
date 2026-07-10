from flask import Blueprint, render_template, request, flash, redirect, url_for, current_app
from flask_login import login_required, current_user
from app import db
from app.models import BlogPost, Donation, VolunteerApplication, Testimonial, Event, GalleryImage, Newsletter, Project, Slider, Staff, ContactMessage, PageSection, Student
from datetime import datetime
import re
import requests

main_bp = Blueprint('main', __name__)


# ========== CONTEXT PROCESSORS ==========

@main_bp.context_processor
def inject_nav_projects():
    """Make projects available in navbar across all pages"""
    try:
        # Don't filter by status until you're sure all projects have status='active'
        nav_projects = Project.query.order_by(Project.id).all()
    except Exception as e:
        print(f"ERROR in inject_nav_projects: {e}")
        nav_projects = []
    return dict(nav_projects=nav_projects)

@main_bp.context_processor
def inject_unread_count():
    """Make unread message count available for admin badge"""
    try:
        if current_user.is_authenticated and current_user.is_admin:
            unread_count = ContactMessage.query.filter_by(is_read=False).count()
        else:
            unread_count = 0
    except:
        unread_count = 0
    return dict(unread_count=unread_count)


@main_bp.context_processor
def inject_current_year():
    """Make current year available for footer copyright"""
    return dict(current_year=datetime.now().year)


# ========== ROUTES ==========

@main_bp.route('/')
def index():
    # ── Sections ──────────────────────────────────────────────
    sections_list = PageSection.query.filter(
        PageSection.name != 'statistics',
        PageSection.name != 'hero'
    ).filter_by(is_active=True).order_by(PageSection.order).all()

    all_sections = {s.name: s.is_active for s in PageSection.query.all()}
    all_sections['statistics'] = True

    # ── Statistics ────────────────────────────────────────────
    active_students = Student.query.filter_by(current_status='Active').count()
    total_students = Student.query.count()
    total_volunteers = VolunteerApplication.query.filter_by(status='approved').count()
    years_of_service = datetime.now().year - 2010
    total_donation_amount = db.session.query(db.func.sum(Donation.amount)).filter_by(status='completed').scalar() or 0
    # ── Section data ──────────────────────────────────────────
    sliders = Slider.query.filter_by(is_active=True).order_by(Slider.order).all() \
        if all_sections.get('hero', True) else []

    projects = Project.query.order_by(Project.id).all() \
        if all_sections.get('projects', True) else []

    testimonials = Testimonial.query.filter_by(is_approved=True).order_by(Testimonial.order).all() \
        if all_sections.get('testimonials', True) else []

    latest_posts = BlogPost.query.order_by(BlogPost.created_at.desc()).limit(3).all() \
        if all_sections.get('blog', True) else []

    gallery_images = GalleryImage.query.order_by(GalleryImage.created_at.desc()).limit(6).all() \
        if all_sections.get('gallery', True) else []

    staff_members = Staff.query.filter_by(is_active=True).order_by(Staff.order).all() \
        if all_sections.get('team', True) else []

    # ── Events: ONLY future events, sorted by nearest date ───
    now = datetime.now()
    all_upcoming = Event.query.filter(
        Event.date >= now
    ).order_by(Event.date.asc()).all()

    featured_events = all_upcoming[:2]
    slider_events = all_upcoming[2:]

    ordered_sections = [s.name for s in sections_list]

    return render_template(
        'main/index.html',
         sliders=sliders,
         projects=projects,
         featured_events=featured_events,
         slider_events=slider_events,
         testimonials=testimonials,
         latest_posts=latest_posts,
         gallery_images=gallery_images,
         staff_members=staff_members,
         sections=all_sections,
         ordered_sections=ordered_sections,
         active_students=active_students,        # NEW
         total_students=total_students,          # UPDATED (now ALL students)
         total_donation_amount=int(total_donation_amount),
         total_volunteers=total_volunteers,
         years_of_service=years_of_service       # NEW
)


@main_bp.route('/about')
def about():
    staff_members = Staff.query.filter_by(is_active=True).order_by(Staff.order).all()
    return render_template('main/about.html', staff_members=staff_members)


@main_bp.route('/donate', methods=['GET', 'POST'])
def donate():
    if request.method == 'POST':
        try:
            amount = float(request.form.get('amount', 0))
            if amount <= 0:
                flash('Please enter a valid donation amount.', 'danger')
                return redirect(url_for('main.donate'))
        except (ValueError, TypeError):
            flash('Please enter a valid donation amount.', 'danger')
            return redirect(url_for('main.donate'))

        is_anonymous = request.form.get('is_anonymous') == 'on'
        message = request.form.get('message', '').strip()

        donation = Donation(
            amount=amount,
            is_anonymous=is_anonymous,
            message=message,
            status='completed',
            user_id=current_user.id if current_user.is_authenticated else None
        )
        db.session.add(donation)
        db.session.commit()
        flash(f'Thank you for your generous donation of ${amount:,.2f}!', 'success')
        return redirect(url_for('main.donate'))

    return render_template('main/donate.html')


@main_bp.route('/volunteer', methods=['GET', 'POST'])
def volunteer():
    if request.method == 'POST':
        # Verify reCAPTCHA first
        recaptcha_response = request.form.get('g-recaptcha-response')
        verify_url = 'https://www.google.com/recaptcha/api/siteverify'
        secret_key = current_app.config.get('RECAPTCHA_SECRET_KEY')
        
        payload = {
            'secret': secret_key,
            'response': recaptcha_response
        }
        
        try:
            response = requests.post(verify_url, data=payload)
            result = response.json()
            
            if not result.get('success'):
                flash('❌ Please complete the reCAPTCHA verification', 'danger')
                return redirect(url_for('main.volunteer'))
        except Exception as e:
            flash('❌ reCAPTCHA verification failed. Please try again.', 'danger')
            return redirect(url_for('main.volunteer'))
        
        # Validate phone and CNIC
        phone = request.form.get('phone', '').strip()
        cnic = request.form.get('cnic', '').strip()

        if not re.match(r'^[0-9]{11}$', phone):
            flash('❌ Phone number must be 11 digits (e.g., 03001234567)', 'danger')
            return redirect(url_for('main.volunteer'))

        if not re.match(r'^[0-9]{5}-[0-9]{7}-[0-9]{1}$', cnic):
            flash('❌ CNIC must be in format: 12345-1234567-1', 'danger')
            return redirect(url_for('main.volunteer'))

        # Create application
        application = VolunteerApplication(
            first_name=request.form.get('first_name', '').strip(),
            last_name=request.form.get('last_name', '').strip(),
            email=request.form.get('email', '').strip(),
            phone=phone,
            cnic=cnic,
            role=request.form.get('role', '').strip(),
            experience=request.form.get('experience', '').strip(),
            availability=request.form.get('availability', '').strip(),
            skills=request.form.get('skills', '').strip(),
            message=request.form.get('message', '').strip(),
            status='pending',
            user_id=current_user.id if current_user.is_authenticated else None
        )
        db.session.add(application)
        db.session.commit()
        flash('✅ Thank you for your application! We will review it and contact you within 5-7 business days.', 'success')
        return redirect(url_for('main.volunteer'))

    # GET request
    recaptcha_site_key = current_app.config.get('RECAPTCHA_SITE_KEY', '6LcExvgsAAAAAOF6QrC3Fa7bgMQfDIkCAHjji7tv')
    return render_template('main/volunteer.html', recaptcha_site_key=recaptcha_site_key)


@main_bp.route('/blog')
def blog():
    page = request.args.get('page', 1, type=int)
    posts = BlogPost.query.order_by(BlogPost.created_at.desc()).paginate(
        page=page, per_page=6, error_out=False
    )
    return render_template('main/blog.html', posts=posts)


@main_bp.route('/blog/<int:post_id>')
def blog_post(post_id):
    post = BlogPost.query.get_or_404(post_id)
    return render_template('main/blog_post.html', post=post)


@main_bp.route('/gallery')
def gallery():
    page = request.args.get('page', 1, type=int)
    images = GalleryImage.query.order_by(GalleryImage.created_at.desc()).paginate(
        page=page, per_page=12, error_out=False
    )
    return render_template('main/gallery.html', images=images)


@main_bp.route('/contact', methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        subject = request.form.get('subject', '').strip()
        message = request.form.get('message', '').strip()

        if not all([name, email, subject, message]):
            flash('Please fill in all fields.', 'danger')
            return redirect(url_for('main.contact'))

        try:
            msg = ContactMessage(
                name=name,
                email=email,
                subject=subject,
                message=message
            )
            db.session.add(msg)
            db.session.commit()
            flash('Your message has been sent successfully! We will get back to you soon.', 'success')
        except Exception as e:
            db.session.rollback()
            current_app.logger.error(f"Contact form error: {str(e)}")
            flash('Something went wrong. Please try again.', 'danger')

        return redirect(url_for('main.contact'))

    return render_template('main/contact.html')


@main_bp.route('/contact-submit', methods=['POST'])
def contact_submit():
    """Legacy contact form handler - redirects to main contact route"""
    return redirect(url_for('main.contact'), code=307)  # 307 preserves POST method


@main_bp.route('/subscribe', methods=['POST'])
def subscribe():
    email = request.form.get('email', '').strip()
    if email:
        existing = Newsletter.query.filter_by(email=email).first()
        if not existing:
            newsletter = Newsletter(
                email=email,
                user_id=current_user.id if current_user.is_authenticated else None
            )
            db.session.add(newsletter)
            db.session.commit()
            flash('Thank you for subscribing to our newsletter!', 'success')
        else:
            flash('You are already subscribed!', 'info')
    else:
        flash('Please provide a valid email address.', 'warning')
    return redirect(request.referrer or url_for('main.index'))


@main_bp.route('/dashboard')
@login_required
def dashboard():
    donations = Donation.query.filter_by(user_id=current_user.id).order_by(
        Donation.created_at.desc()
    ).all()
    
    volunteer_app = VolunteerApplication.query.filter_by(
        user_id=current_user.id
    ).order_by(VolunteerApplication.created_at.desc()).first()
    
    total_donated = sum(d.amount for d in donations if d.status == 'completed')
    
    return render_template(
        'main/dashboard.html',
        donations=donations,
        volunteer_app=volunteer_app,
        total_donated=total_donated
    )


@main_bp.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    if request.method == 'POST':
        current_user.first_name = request.form.get('first_name', '').strip()
        current_user.last_name = request.form.get('last_name', '').strip()
        current_user.phone = request.form.get('phone', '').strip()
        
        try:
            db.session.commit()
            flash('Profile updated successfully!', 'success')
        except Exception as e:
            db.session.rollback()
            current_app.logger.error(f"Profile update error: {str(e)}")
            flash('Something went wrong. Please try again.', 'danger')
            
        return redirect(url_for('main.profile'))
        
    return render_template('main/profile.html')


@main_bp.route('/project/<int:project_id>')
def project_detail(project_id):
    project = Project.query.get_or_404(project_id)
    return render_template('main/project_detail.html', project=project)