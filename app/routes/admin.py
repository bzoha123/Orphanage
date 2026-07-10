from flask import Blueprint, current_app, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from functools import wraps
from app import db
from app.models import ProjectSection, User, Donation, VolunteerApplication, BlogPost, GalleryImage, Staff, Event, Testimonial, Project, Slider, Page, PageSection, Student, Expense
from werkzeug.utils import secure_filename
from sqlalchemy import or_, func
from app.utils.image_helper import allowed_file, validate_image_size
import os
import uuid
from datetime import datetime
import random
import string
# from app.utils.validators import validate_name_student, validate_phone_student, validate_cnic_student
import re


def validate_phone_student(phone):
    """Validate Pakistani phone number (11 digits)"""
    if not phone:
        return True, ""  # Phone is optional
    if not re.match(r'^[0-9]{11}$', phone):
        return False, "Phone number must be exactly 11 digits (e.g., 03001234567)"
    return True, ""

def validate_cnic_student(cnic):
    """Validate CNIC (13 digits)"""
    if not cnic:
        return True, ""  # CNIC is optional
    if not re.match(r'^[0-9]{13}$', cnic):
        return False, "CNIC must be exactly 13 digits"
    return True, ""

def validate_name_student(name, field_name="Name"):
    """Validate name (letters and spaces only)"""
    if not name:
        return False, f"{field_name} is required"
    if not re.match(r'^[A-Za-z\s]{2,100}$', name):
        return False, f"{field_name} must contain only letters and spaces"
    return True, ""
admin_bp = Blueprint('admin', __name__)

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            flash('Access denied. Admin privileges required.', 'danger')
            return redirect(url_for('main.index'))
        return f(*args, **kwargs)
    return decorated_function

@admin_bp.context_processor
def inject_unread_count():
    try:
        from app.models import ContactMessage
        unread_count = ContactMessage.query.filter_by(is_read=False).count()
    except:
        unread_count = 0
    return dict(unread_count=unread_count)
# Dashboard
@admin_bp.route('/')
@login_required
@admin_required
def dashboard():
    total_users = User.query.count()
    total_donations = Donation.query.count()
    total_volunteers = VolunteerApplication.query.count()
    total_posts = BlogPost.query.count()
    recent_donations = Donation.query.order_by(Donation.created_at.desc()).limit(5).all()
    recent_users = User.query.order_by(User.created_at.desc()).limit(5).all()
    return render_template('admin/dashboard.html', 
                         total_users=total_users,
                         total_donations=total_donations,
                         total_volunteers=total_volunteers,
                         total_posts=total_posts,
                         recent_donations=recent_donations,
                         recent_users=recent_users)

# User Management
@admin_bp.route('/users')
@login_required
@admin_required
def users():
    users = User.query.all()
    return render_template('admin/users.html', users=users)

@admin_bp.route('/user/make_admin/<int:user_id>')
@login_required
@admin_required
def make_admin(user_id):
    user = User.query.get_or_404(user_id)
    if user.id == current_user.id:
        flash('You are already admin!', 'warning')
    else:
        user.is_admin = True
        db.session.commit()
        flash(f'{user.username} is now an admin.', 'success')
    return redirect(url_for('admin.users'))

@admin_bp.route('/user/remove_admin/<int:user_id>')
@login_required
@admin_required
def remove_admin(user_id):
    user = User.query.get_or_404(user_id)
    if user.id == current_user.id:
        flash('You cannot remove your own admin rights!', 'danger')
    else:
        user.is_admin = False
        db.session.commit()
        flash(f'{user.username} is no longer an admin.', 'success')
    return redirect(url_for('admin.users'))

@admin_bp.route('/user/delete/<int:user_id>')
@login_required
@admin_required
def delete_user(user_id):
    user = User.query.get_or_404(user_id)
    if user.id == current_user.id:
        flash('You cannot delete yourself!', 'danger')
    else:
        db.session.delete(user)
        db.session.commit()
        flash(f'User {user.username} deleted.', 'success')
    return redirect(url_for('admin.users'))

# Donation Management
@admin_bp.route('/donations')
@login_required
@admin_required
def donations():
    donations = Donation.query.order_by(Donation.created_at.desc()).all()
    total_amount = sum(d.amount for d in donations)
    return render_template('admin/donations.html', donations=donations, total_amount=total_amount)

# Volunteer Management
# Volunteer Management
@admin_bp.route('/volunteers')
@login_required
@admin_required
def volunteers():
    volunteers = VolunteerApplication.query.order_by(VolunteerApplication.applied_at.desc()).all()
    return render_template('admin/volunteers.html', volunteers=volunteers)

@admin_bp.route('/volunteer/add', methods=['GET', 'POST'])
@login_required
@admin_required
def add_volunteer():
    if request.method == 'POST':
        volunteer = VolunteerApplication(
            first_name=request.form.get('first_name'),
            last_name=request.form.get('last_name'),
            email=request.form.get('email'),
            phone=request.form.get('phone'),
            cnic=request.form.get('cnic'),
            role=request.form.get('role'),
            experience=request.form.get('experience'),
            availability=request.form.get('availability'),
            skills=request.form.get('skills'),
            status=request.form.get('status'),
            message='Added by admin'
        )
        db.session.add(volunteer)
        db.session.commit()
        flash(f'✅ Volunteer {volunteer.first_name} {volunteer.last_name} added!', 'success')
        return redirect(url_for('admin.volunteers'))
    
    return render_template('admin/volunteer_add.html')

@admin_bp.route('/volunteer/approve/<int:vol_id>', methods=['POST'])
@login_required
@admin_required
def approve_volunteer(vol_id):
    from datetime import datetime
    
    volunteer = VolunteerApplication.query.get_or_404(vol_id)
    joining_date = datetime.strptime(request.form.get('joining_date'), '%Y-%m-%d')
    salary = float(request.form.get('salary'))
    
    volunteer.status = 'approved'
    volunteer.joining_date = joining_date
    volunteer.salary = salary
    db.session.commit()
    
    flash(f'✅ Volunteer {volunteer.first_name} {volunteer.last_name} has been approved!', 'success')
    return redirect(url_for('admin.volunteers'))
    volunteer = VolunteerApplication.query.get_or_404(vol_id)
    volunteer.status = 'approved'
    db.session.commit()
    flash(f'✅ Volunteer application approved!', 'success')
    return redirect(url_for('admin.volunteers'))
@admin_bp.route('/volunteer/details/<int:vol_id>')
@login_required
@admin_required
def volunteer_details(vol_id):
    from flask import jsonify
    volunteer = VolunteerApplication.query.get_or_404(vol_id)
    return jsonify({
        'id': volunteer.id,
        'first_name': volunteer.first_name,
        'last_name': volunteer.last_name,
        'email': volunteer.email,
        'phone': volunteer.phone,
        'cnic': volunteer.cnic,
        'role': volunteer.role,
        'experience': volunteer.experience,
        'availability': volunteer.availability,
        'skills': volunteer.skills,
        'message': volunteer.message,
        'status': volunteer.status,
        'joining_date': volunteer.joining_date.strftime('%Y-%m-%d') if volunteer.joining_date else None,
        'salary': volunteer.salary,
        'applied_at': volunteer.applied_at.strftime('%Y-%m-%d %H:%M')
    })

@admin_bp.route('/volunteer/reject/<int:vol_id>')
@login_required
@admin_required
def reject_volunteer(vol_id):
    volunteer = VolunteerApplication.query.get_or_404(vol_id)
    volunteer.status = 'rejected'
    db.session.commit()
    flash(f'✅ Volunteer application rejected.', 'warning')
    return redirect(url_for('admin.volunteers'))
# Blog Management
@admin_bp.route('/blog')
@login_required
@admin_required
def blog():
    posts = BlogPost.query.order_by(BlogPost.created_at.desc()).all()
    return render_template('admin/blog.html', posts=posts)
@admin_bp.route('/volunteer/edit/<int:vol_id>', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_volunteer(vol_id):
    volunteer = VolunteerApplication.query.get_or_404(vol_id)
    
    if request.method == 'POST':
        volunteer.first_name = request.form.get('first_name')
        volunteer.last_name = request.form.get('last_name')
        volunteer.email = request.form.get('email')
        volunteer.phone = request.form.get('phone')
        volunteer.cnic = request.form.get('cnic')
        volunteer.role = request.form.get('role')
        volunteer.experience = request.form.get('experience')
        volunteer.availability = request.form.get('availability')
        volunteer.skills = request.form.get('skills')
        volunteer.message = request.form.get('message')
        volunteer.status = request.form.get('status')
        
        # Update joining date and salary if approved
        if volunteer.status == 'approved':
            if request.form.get('joining_date'):
                from datetime import datetime
                volunteer.joining_date = datetime.strptime(request.form.get('joining_date'), '%Y-%m-%d')
            if request.form.get('salary'):
                volunteer.salary = float(request.form.get('salary'))
        
        db.session.commit()
        flash(f'✅ Volunteer {volunteer.first_name} {volunteer.last_name} updated!', 'success')
        return redirect(url_for('admin.volunteers'))
    
    return render_template('admin/volunteer_edit.html', volunteer=volunteer)

@admin_bp.route('/volunteer/delete/<int:vol_id>')
@login_required
@admin_required
def delete_volunteer(vol_id):
    volunteer = VolunteerApplication.query.get_or_404(vol_id)
    name = f"{volunteer.first_name} {volunteer.last_name}"
    db.session.delete(volunteer)
    db.session.commit()
    flash(f'✅ Volunteer {name} deleted!', 'success')
    return redirect(url_for('admin.volunteers'))
@admin_bp.route('/blog/new', methods=['GET', 'POST'])
@login_required
@admin_required
def new_blog_post():
    if request.method == 'POST':
        title = request.form.get('title')
        content = request.form.get('content')
        excerpt = request.form.get('excerpt')
        
        post = BlogPost(
            title=title,
            content=content,
            excerpt=excerpt,
            author=current_user.username
        )
        db.session.add(post)
        db.session.commit()
        flash('Blog post created successfully!', 'success')
        return redirect(url_for('admin.blog'))
    
    return render_template('admin/blog_form.html')

@admin_bp.route('/blog/edit/<int:post_id>', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_blog_post(post_id):
    post = BlogPost.query.get_or_404(post_id)
    
    if request.method == 'POST':
        post.title = request.form.get('title')
        post.content = request.form.get('content')
        post.excerpt = request.form.get('excerpt')
        db.session.commit()
        flash('Blog post updated!', 'success')
        return redirect(url_for('admin.blog'))
    
    return render_template('admin/blog_form.html', post=post)

@admin_bp.route('/blog/delete/<int:post_id>')
@login_required
@admin_required
def delete_blog_post(post_id):
    post = BlogPost.query.get_or_404(post_id)
    db.session.delete(post)
    db.session.commit()
    flash('Blog post deleted!', 'success')
    return redirect(url_for('admin.blog'))

# Gallery Management
@admin_bp.route('/gallery')
@login_required
@admin_required
def gallery():
    images = GalleryImage.query.order_by(GalleryImage.created_at.desc()).all()
    return render_template('admin/gallery.html', images=images)


@admin_bp.route('/gallery/upload', methods=['POST'])
@login_required
@admin_required
def upload_gallery():
    title = request.form.get('title', '').strip()
    image_link = request.form.get('image_link', '').strip()
    image_url = request.form.get('image_url', '').strip()
    file = request.files.get('image_file')
    
    # Check if at least one image source is provided
    has_file = file and file.filename != ''
    has_url = bool(image_url)
    
    if not has_file and not has_url:
        flash('❌ Please either upload an image file OR provide an image URL!', 'danger')
        return redirect(url_for('admin.gallery'))
    
    if has_file and has_url:
        flash('❌ Please use ONLY ONE option - either upload a file OR paste a URL, not both!', 'danger')
        return redirect(url_for('admin.gallery'))
    
    # Handle URL image
    if has_url:
        # Basic validation for image URL
        if not image_url.lower().endswith(('.jpg', '.jpeg', '.png', '.gif', '.webp')):
            # Check if URL contains image-like patterns
            if not any(ext in image_url.lower() for ext in ['images', 'img', 'photo', 'gallery']):
                flash('❌ URL must be a direct image link (ending with .jpg, .png, .gif, .webp)', 'danger')
                return redirect(url_for('admin.gallery'))
        
        try:
            image = GalleryImage(
                title=title if title else None,
                image_url=image_url,
                image_link=image_link if image_link else None
            )
            db.session.add(image)
            db.session.commit()
            flash('✅ Image added successfully from URL!', 'success')
        except Exception as e:
            db.session.rollback()
            flash(f'❌ Error saving image: {str(e)}', 'danger')
        
        return redirect(url_for('admin.gallery'))
    
    # Handle file upload
    if has_file:
        if not allowed_file(file.filename):
            flash('❌ Invalid file type! Allowed: JPG, PNG, GIF, WEBP. Image was NOT uploaded.', 'danger')
            return redirect(url_for('admin.gallery'))
        
        filename = secure_filename(file.filename)
        name, ext = os.path.splitext(filename)
        filename = f"{name}_{datetime.now().strftime('%Y%m%d%H%M%S')}{ext}"
        
        temp_path = os.path.join('app/static/uploads/', filename)
        file.save(temp_path)
        
        is_valid, message = validate_image_size(temp_path, 1200, 800)
        
        if is_valid:
            image = GalleryImage(
                title=title if title else None,
                image=filename,
                image_link=image_link if image_link else None
            )
            db.session.add(image)
            db.session.commit()
            flash(message, 'success')
        else:
            os.remove(temp_path)
            flash(message, 'danger')
    
    return redirect(url_for('admin.gallery'))


@admin_bp.route('/gallery/edit/<int:image_id>', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_gallery_image(image_id):
    image = GalleryImage.query.get_or_404(image_id)
    
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        image_link = request.form.get('image_link', '').strip()
        new_image_url = request.form.get('image_url', '').strip()
        file = request.files.get('image_file')
        
        image.title = title if title else None
        image.image_link = image_link if image_link else None
        
        # Update image URL if provided
        if new_image_url:
            # Delete old uploaded file if exists
            if image.image:
                old_filepath = os.path.join('app/static/uploads/', image.image)
                if os.path.exists(old_filepath):
                    os.remove(old_filepath)
                image.image = None
            
            image.image_url = new_image_url
            db.session.commit()
            flash('Image updated successfully from URL!', 'success')
            return redirect(url_for('admin.gallery'))
        
        # Update uploaded file if provided
        if file and file.filename != '':
            if allowed_file(file.filename):
                # Delete old file
                if image.image:
                    old_filepath = os.path.join('app/static/uploads/', image.image)
                    if os.path.exists(old_filepath):
                        os.remove(old_filepath)
                
                filename = secure_filename(file.filename)
                name, ext = os.path.splitext(filename)
                filename = f"{name}_{datetime.now().strftime('%Y%m%d%H%M%S')}{ext}"
                filepath = os.path.join('app/static/uploads/', filename)
                file.save(filepath)
                
                is_valid, message = validate_image_size(filepath, 1200, 800)
                if is_valid:
                    image.image = filename
                    image.image_url = None  # Clear URL if switching to file
                    flash('Image file updated successfully!', 'success')
                else:
                    os.remove(filepath)
                    flash(message, 'danger')
                    return redirect(url_for('admin.edit_gallery_image', image_id=image_id))
            else:
                flash('❌ Invalid file type!', 'danger')
                return redirect(url_for('admin.edit_gallery_image', image_id=image_id))
        
        db.session.commit()
        flash('Image details updated successfully!', 'success')
        return redirect(url_for('admin.gallery'))
    
    return render_template('admin/gallery_edit.html', image=image)


@admin_bp.route('/gallery/delete/<int:image_id>')
@login_required
@admin_required
def delete_gallery_image(image_id):
    image = GalleryImage.query.get_or_404(image_id)
    
    # Delete uploaded file if exists
    if image.image:
        filepath = os.path.join('app/static/uploads/', image.image)
        if os.path.exists(filepath):
            os.remove(filepath)
    
    db.session.delete(image)
    db.session.commit()
    
    flash('Image deleted successfully!', 'success')
    return redirect(url_for('admin.gallery'))


@admin_bp.route('/staff')
@login_required
@admin_required
def staff():
    staff_members = Staff.query.order_by(Staff.order).all()
    return render_template('admin/staff.html', staff=staff_members)

@admin_bp.route('/staff/new', methods=['GET', 'POST'])
@login_required
@admin_required
def new_staff():
    if request.method == 'POST':
        name = request.form.get('name')
        position = request.form.get('position')
        bio = request.form.get('bio')
        email = request.form.get('email')
        twitter = request.form.get('twitter')
        facebook = request.form.get('facebook')
        instagram = request.form.get('instagram')
        order = request.form.get('order', 0)
        
        image_file = None
        if 'image' in request.files:
            file = request.files['image']
            if file and file.filename:
                # Save into app/static/uploads using an ABSOLUTE path so files
                # always land in the right place no matter where the server was started.
                upload_dir = os.path.join(current_app.root_path, 'static', 'uploads')
                os.makedirs(upload_dir, exist_ok=True)

                filename = secure_filename(file.filename)
                name_part, ext = os.path.splitext(filename)
                unique_filename = f"{name_part}_{datetime.now().strftime('%Y%m%d%H%M%S')}{ext}"
                file.save(os.path.join(upload_dir, unique_filename))
                image_file = unique_filename
        
        staff = Staff(
            name=name,
            position=position,
            bio=bio,
            email=email,
            twitter=twitter,
            facebook=facebook,
            instagram=instagram,
            image=image_file,
            order=int(order),
            is_active=True
        )
        db.session.add(staff)
        db.session.commit()
        flash('Staff member added successfully!', 'success')
        return redirect(url_for('admin.staff'))
    
    return render_template('admin/staff_form.html')

@admin_bp.route('/staff/edit/<int:staff_id>', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_staff(staff_id):
    staff = Staff.query.get_or_404(staff_id)
    
    if request.method == 'POST':
        staff.name = request.form.get('name')
        staff.position = request.form.get('position')
        staff.bio = request.form.get('bio')
        staff.email = request.form.get('email')
        staff.twitter = request.form.get('twitter')
        staff.facebook = request.form.get('facebook')
        staff.instagram = request.form.get('instagram')
        staff.order = int(request.form.get('order', 0))
        staff.is_active = request.form.get('is_active') == 'on'
        
        if 'image' in request.files:
            file = request.files['image']
            if file and file.filename:
                upload_dir = os.path.join(current_app.root_path, 'static', 'uploads')
                os.makedirs(upload_dir, exist_ok=True)

                # Delete old image if exists
                if staff.image:
                    old_path = os.path.join(upload_dir, staff.image)
                    if os.path.exists(old_path):
                        os.remove(old_path)

                filename = secure_filename(file.filename)
                name_part, ext = os.path.splitext(filename)
                unique_filename = f"{name_part}_{datetime.now().strftime('%Y%m%d%H%M%S')}{ext}"
                file.save(os.path.join(upload_dir, unique_filename))
                staff.image = unique_filename
        
        db.session.commit()
        flash('Staff member updated!', 'success')
        return redirect(url_for('admin.staff'))
    
    return render_template('admin/staff_form.html', staff=staff)
@admin_bp.route('/staff/delete/<int:staff_id>')
@login_required
@admin_required
def delete_staff(staff_id):
    staff = Staff.query.get_or_404(staff_id)
    if staff.image:
        filepath = os.path.join(current_app.root_path, 'static', 'uploads', staff.image)
        if os.path.exists(filepath):
            os.remove(filepath)
    db.session.delete(staff)
    db.session.commit()
    flash('Staff member deleted!', 'success')
    return redirect(url_for('admin.staff'))

# Event Management
@admin_bp.route('/events')
@login_required
@admin_required
def events():
    events = Event.query.order_by(Event.date.desc()).all()
    return render_template('admin/events.html', events=events)

@admin_bp.route('/events/new', methods=['GET', 'POST'])
@login_required
@admin_required
def new_event():
    from datetime import datetime
    
    if request.method == 'POST':
        title = request.form.get('title')
        description = request.form.get('description')
        date_str = request.form.get('date')
        location = request.form.get('location')
        max_participants = request.form.get('max_participants')
        
        date = datetime.strptime(date_str, '%Y-%m-%d')
        
        image_file = None
        if 'image' in request.files:
            file = request.files['image']
            if file and file.filename:
                if not allowed_file(file.filename):
                    flash('❌ Invalid file type! Allowed: JPG, PNG, GIF, WEBP. Image was NOT uploaded.', 'danger')
                    return redirect(url_for('admin.new_event'))
                
                filename = secure_filename(file.filename)
                temp_path = os.path.join('app/static/uploads/', filename)
                file.save(temp_path)
                
                is_valid, message = validate_image_size(temp_path, 800, 600)
                
                if is_valid:
                    image_file = filename
                    flash(message, 'success')
                else:
                    os.remove(temp_path)
                    flash(message, 'danger')
                    return redirect(url_for('admin.new_event'))
        
        event = Event(
            title=title,
            description=description,
            date=date,
            location=location,
            image=image_file,
            max_participants=int(max_participants) if max_participants else None,
            is_upcoming=True
        )
        db.session.add(event)
        db.session.commit()
        flash('Event created successfully!', 'success')
        return redirect(url_for('admin.events'))
    
    return render_template('admin/event_form.html')

@admin_bp.route('/events/delete/<int:event_id>')
@login_required
@admin_required
def delete_event(event_id):
    event = Event.query.get_or_404(event_id)
    if event.image:
        filepath = os.path.join('app/static/uploads/', event.image)
        if os.path.exists(filepath):
            os.remove(filepath)
    db.session.delete(event)
    db.session.commit()
    flash('Event deleted!', 'success')
    return redirect(url_for('admin.events'))





def allowed_file(filename):
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def allowed_pdf_file(filename):
    """Security check for the combined student documents upload: PDF only."""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() == 'pdf'


def save_project_images(project, files):
    """Save banner and card images only — no section logic here."""
    # Banner image
    file = files.get('banner_image')
    if file and file.filename and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        _, ext = os.path.splitext(filename)
        filename = f"banner_{project.id}_{datetime.now().strftime('%Y%m%d%H%M%S')}{ext}"
        filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        if project.banner_image:
            old = os.path.join(current_app.config['UPLOAD_FOLDER'], project.banner_image)
            if os.path.exists(old):
                os.remove(old)
        project.banner_image = filename

    # Card image
    file = files.get('image')
    if file and file.filename and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        _, ext = os.path.splitext(filename)
        filename = f"project_{project.id}_{datetime.now().strftime('%Y%m%d%H%M%S')}{ext}"
        filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        if project.image:
            old = os.path.join(current_app.config['UPLOAD_FOLDER'], project.image)
            if os.path.exists(old):
                os.remove(old)
        project.image = filename


def save_project_sections(project, request):
    """Save content and image sections from the project form."""
    existing_ids = []
    idx = 1

    while True:
        type_key = f'section_type_{idx}'
        if type_key not in request.form:
            break

        section_type = request.form.get(type_key, '').strip()
        section_id   = request.form.get(f'section_id_{idx}', '').strip()

        # Skip any blank entries
        if not section_type:
            idx += 1
            continue

        # Get existing or create new
        if section_id:
            section = ProjectSection.query.get(int(section_id))
            if not section:
                section = ProjectSection(project_id=project.id)
                db.session.add(section)
        else:
            section = ProjectSection(project_id=project.id)
            db.session.add(section)

        section.section_type = section_type
        section.order = idx

        if section_type == 'content':
            section.title   = request.form.get(f'section_title_{idx}', '').strip() or None
            section.content = request.form.get(f'section_content_{idx}', '').strip() or None

        elif section_type == 'image':
            section.image_caption = request.form.get(f'section_caption_{idx}', '').strip() or None
            file = request.files.get(f'section_image_{idx}')
            if file and file.filename and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                _, ext = os.path.splitext(filename)
                filename = f"section_{project.id}_{idx}_{datetime.now().strftime('%Y%m%d%H%M%S')}{ext}"
                filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
                file.save(filepath)
                if section.image:
                    old = os.path.join(current_app.config['UPLOAD_FOLDER'], section.image)
                    if os.path.exists(old):
                        os.remove(old)
                section.image = filename

        if section_id:
            existing_ids.append(int(section_id))

        idx += 1

    # Delete any sections that were removed in the form
    if existing_ids:
        ProjectSection.query.filter(
            ProjectSection.project_id == project.id,
            ~ProjectSection.id.in_(existing_ids)
        ).delete(synchronize_session=False)
    elif idx == 1:
        # No sections submitted at all — delete all existing
        ProjectSection.query.filter_by(project_id=project.id).delete()

@admin_bp.route('/projects')
@login_required
def projects():
    projects = Project.query.order_by(Project.created_at.desc()).all()
    return render_template('admin/projects.html', projects=projects)


@admin_bp.route('/project/new', methods=['GET', 'POST'])
@login_required
def new_project():
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        if not title:
            flash('Title is required!', 'danger')
            return redirect(request.url)
        
        project = Project(
            title=title,
            subtitle=request.form.get('subtitle', '').strip() or None,
            description=request.form.get('description', '').strip() or None,
            status=request.form.get('status', 'active'),
            icon=request.form.get('icon', 'fas fa-hands-helping'),
        )
        db.session.add(project)
        db.session.flush()  # Get project.id
        
        save_project_images(project, request.files)
        save_project_sections(project, request)
        
        db.session.commit()
        flash('Project created!', 'success')
        return redirect(url_for('admin.projects'))
    
    return render_template('admin/project_form.html')


@admin_bp.route('/project/edit/<int:project_id>', methods=['GET', 'POST'])
@login_required
def edit_project(project_id):
    project = Project.query.get_or_404(project_id)
    
    if request.method == 'POST':
        project.title = request.form.get('title')
        project.subtitle = request.form.get('subtitle', '').strip() or None
        project.description = request.form.get('description', '').strip() or None
        project.status = request.form.get('status', 'active')
        project.icon = request.form.get('icon', 'fas fa-hands-helping')
        
        save_project_images(project, request.files)
        save_project_sections(project, request)
        
        db.session.commit()
        flash('Project updated!', 'success')
        return redirect(url_for('admin.projects'))
    
    return render_template('admin/project_form.html', project=project)


@admin_bp.route('/project/delete/<int:project_id>')
@login_required
def delete_project(project_id):
    project = Project.query.get_or_404(project_id)
    
    # Delete images
    for img in [project.image, project.banner_image]:
        if img:
            path = os.path.join(current_app.config['UPLOAD_FOLDER'], img)
            if os.path.exists(path):
                os.remove(path)
    
    for section in project.sections:
        if section.image:
            path = os.path.join(current_app.config['UPLOAD_FOLDER'], section.image)
            if os.path.exists(path):
                os.remove(path)
    
    db.session.delete(project)
    db.session.commit()
    flash('Project deleted!', 'success')
    return redirect(url_for('admin.projects'))
    """Save project content sections"""
    existing_ids = []
    idx = 1
    
    while True:
        type_key = f'section_type_{idx}'
        if type_key not in request.form:
            break
        
        section_id = request.form.get(f'section_id_{idx}')
        section_type = request.form.get(type_key)
        
        print(f"DEBUG Section {idx}: id={section_id}, type={section_type}")  # Debug
        
        if section_id and section_id.strip():
            section = ProjectSection.query.get(int(section_id))
        else:
            section = ProjectSection(project_id=project.id)
            db.session.add(section)
            db.session.flush()  # Get section ID
        
        section.section_type = section_type
        section.order = idx
        
        if section_type == 'content':
            section.title = request.form.get(f'section_title_{idx}', '').strip() or None
            section.content = request.form.get(f'section_content_{idx}', '').strip() or None
            print(f"  -> Content: title={section.title}, content_len={len(section.content) if section.content else 0}")
            
        elif section_type == 'image':
            section.image_caption = request.form.get(f'section_caption_{idx}', '').strip() or None
            
            # Handle image upload
            file_key = f'section_image_{idx}'
            print(f"  -> Looking for file: {file_key}")
            print(f"  -> Files in request: {list(request.files.keys())}")
            
            if file_key in request.files:
                file = request.files[file_key]
                print(f"  -> File found: {file.filename}")
                
                if file and file.filename and allowed_file(file.filename):
                    # Save the file
                    fname = secure_filename(file.filename)
                    name, ext = os.path.splitext(fname)
                    fname = f"section_{project.id}_{idx}_{datetime.now().strftime('%Y%m%d%H%M%S')}{ext}"
                    filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], fname)
                    file.save(filepath)
                    print(f"  -> Saved to: {filepath}")
                    
                    # Delete old image
                    if section.image:
                        old_path = os.path.join(current_app.config['UPLOAD_FOLDER'], section.image)
                        if os.path.exists(old_path):
                            os.remove(old_path)
                    
                    section.image = fname
                    print(f"  -> Image saved as: {fname}")
                else:
                    print(f"  -> File empty or invalid")
            else:
                print(f"  -> No file for key: {file_key}")
        
        if section_id and section_id.strip():
            existing_ids.append(int(section_id))
        
        idx += 1
    
    # Delete removed sections
    if existing_ids:
        ProjectSection.query.filter(
            ProjectSection.project_id == project.id,
            ~ProjectSection.id.in_(existing_ids)
        ).delete(synchronize_session=False)
    
    print(f"DEBUG: Saved {idx-1} sections for project {project.id}")

# Testimonial Management
@admin_bp.route('/testimonials')
@login_required
@admin_required
def testimonials():
    testimonials = Testimonial.query.order_by(Testimonial.order).all()
    return render_template('admin/testimonials.html', testimonials=testimonials)

@admin_bp.route('/testimonial/new', methods=['GET', 'POST'])
@login_required
@admin_required
def new_testimonial():
    if request.method == 'POST':
        name = request.form.get('name')
        role = request.form.get('role')
        content = request.form.get('content')
        
        # Safe type conversion
        rating_value = request.form.get('rating')
        rating = int(rating_value) if rating_value and rating_value.isdigit() else 5
        
        order_value = request.form.get('order')
        order = int(order_value) if order_value and order_value.isdigit() else 0
        
        is_approved = request.form.get('is_approved') == 'on'
        
        image_file = None
        if 'image' in request.files:
            file = request.files['image']
            if file and file.filename:
                if not allowed_file(file.filename):
                    flash('❌ Invalid file type! Allowed: JPG, PNG, GIF, WEBP. Image was NOT uploaded.', 'danger')
                    return redirect(url_for('admin.new_testimonial'))
                
                filename = secure_filename(file.filename)
                temp_path = os.path.join('app/static/uploads/', filename)
                file.save(temp_path)
                file.close()  # Explicitly close the file
                
                import time
                time.sleep(0.1)  # Small delay to ensure file is released
                
                is_valid, message = validate_image_size(temp_path, 200, 200)
                
                if is_valid:
                    image_file = filename
                    flash(message, 'success')
                else:
                    # Try to delete the file safely
                    try:
                        if os.path.exists(temp_path):
                            os.remove(temp_path)
                    except Exception as e:
                        print(f"Could not delete file: {e}")
                    flash(message, 'danger')
                    return redirect(url_for('admin.new_testimonial'))
        
        testimonial = Testimonial(
            name=name,
            role=role,
            content=content,
            rating=rating,
            order=order,
            is_approved=is_approved,
            image=image_file
        )
        db.session.add(testimonial)
        db.session.commit()
        flash('Testimonial added successfully!', 'success')
        return redirect(url_for('admin.testimonials'))
    
    return render_template('admin/testimonial_form.html')

@admin_bp.route('/testimonial/edit/<int:test_id>', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_testimonial(test_id):
    testimonial = Testimonial.query.get_or_404(test_id)
    
    if request.method == 'POST':
        testimonial.name = request.form.get('name')
        testimonial.role = request.form.get('role')
        testimonial.content = request.form.get('content')
        
        rating_value = request.form.get('rating')
        testimonial.rating = int(rating_value) if rating_value and rating_value.isdigit() else 5
        
        order_value = request.form.get('order')
        testimonial.order = int(order_value) if order_value and order_value.isdigit() else 0
        
        testimonial.is_approved = request.form.get('is_approved') == 'on'
        
        if 'image' in request.files:
            file = request.files['image']
            if file and file.filename:
                if not allowed_file(file.filename):
                    flash('❌ Invalid file type! Allowed: JPG, PNG, GIF, WEBP. Image was NOT uploaded.', 'danger')
                    return redirect(url_for('admin.edit_testimonial', test_id=test_id))
                
                filename = secure_filename(file.filename)
                temp_path = os.path.join('app/static/uploads/', filename)
                file.save(temp_path)
                file.close()
                
                import time
                time.sleep(0.1)
                
                is_valid, message = validate_image_size(temp_path, 200, 200)
                
                if is_valid:
                    # Delete old image safely
                    if testimonial.image:
                        old_path = os.path.join('app/static/uploads/', testimonial.image)
                        try:
                            if os.path.exists(old_path):
                                os.remove(old_path)
                        except Exception as e:
                            print(f"Could not delete old image: {e}")
                    
                    testimonial.image = filename
                    flash(message, 'success')
                else:
                    try:
                        if os.path.exists(temp_path):
                            os.remove(temp_path)
                    except Exception as e:
                        print(f"Could not delete file: {e}")
                    flash(message, 'danger')
                    return redirect(url_for('admin.edit_testimonial', test_id=test_id))
        
        db.session.commit()
        flash('Testimonial updated!', 'success')
        return redirect(url_for('admin.testimonials'))
    
    return render_template('admin/testimonial_form.html', testimonial=testimonial)
    testimonial = Testimonial.query.get_or_404(test_id)
    
    if request.method == 'POST':
        testimonial.name = request.form.get('name')
        testimonial.role = request.form.get('role')
        testimonial.content = request.form.get('content')
        
        # Safe type conversion - prevent NoneType error
        rating_value = request.form.get('rating')
        testimonial.rating = int(rating_value) if rating_value and rating_value.isdigit() else 5
        
        order_value = request.form.get('order')
        testimonial.order = int(order_value) if order_value and order_value.isdigit() else 0
        
        testimonial.is_approved = request.form.get('is_approved') == 'on'
        
        if 'image' in request.files:
            file = request.files['image']
            if file and file.filename:
                if not allowed_file(file.filename):
                    flash('❌ Invalid file type! Allowed: JPG, PNG, GIF, WEBP. Image was NOT uploaded.', 'danger')
                    return redirect(url_for('admin.edit_testimonial', test_id=test_id))
                
                filename = secure_filename(file.filename)
                temp_path = os.path.join('app/static/uploads/', filename)
                file.save(temp_path)
                
                is_valid, message = validate_image_size(temp_path, 200, 200)
                
                if is_valid:
                    # Delete old image
                    if testimonial.image:
                        old_path = os.path.join('app/static/uploads/', testimonial.image)
                        if os.path.exists(old_path):
                            os.remove(old_path)
                    testimonial.image = filename
                    flash(message, 'success')
                else:
                    os.remove(temp_path)
                    flash(message, 'danger')
                    return redirect(url_for('admin.edit_testimonial', test_id=test_id))
        
        db.session.commit()
        flash('Testimonial updated!', 'success')
        return redirect(url_for('admin.testimonials'))
    
    return render_template('admin/testimonial_form.html', testimonial=testimonial)

@admin_bp.route('/testimonial/delete/<int:test_id>')
@login_required
@admin_required
def delete_testimonial(test_id):
    testimonial = Testimonial.query.get_or_404(test_id)
    if testimonial.image:
        filepath = os.path.join('app/static/uploads/', testimonial.image)
        if os.path.exists(filepath):
            os.remove(filepath)
    db.session.delete(testimonial)
    db.session.commit()
    flash('Testimonial deleted!', 'success')
    return redirect(url_for('admin.testimonials'))

@admin_bp.route('/testimonial/approve/<int:test_id>')
@login_required
@admin_required
def approve_testimonial(test_id):
    testimonial = Testimonial.query.get_or_404(test_id)
    testimonial.is_approved = True
    db.session.commit()
    flash('Testimonial approved!', 'success')
    return redirect(url_for('admin.testimonials'))

@admin_bp.route('/testimonial/reject/<int:test_id>')
@login_required
@admin_required
def reject_testimonial(test_id):
    testimonial = Testimonial.query.get_or_404(test_id)
    testimonial.is_approved = False
    db.session.commit()
    flash('Testimonial hidden.', 'warning')
    return redirect(url_for('admin.testimonials'))
# Slider Management
@admin_bp.route('/sliders')
@login_required
@admin_required
def sliders():
    sliders = Slider.query.order_by(Slider.order).all()
    return render_template('admin/sliders.html', sliders=sliders)

@admin_bp.route('/slider/new', methods=['GET', 'POST'])
@login_required
@admin_required
def new_slider():
    if request.method == 'POST':
        title = request.form.get('title')
        subtitle = request.form.get('subtitle')
        button_text = request.form.get('button_text')
        button_link = request.form.get('button_link')
        order = safe_int(request.form.get('order'), 0)
        media_type = request.form.get('media_type', 'image')
        
        image_file = None
        video_file = None
        
        if media_type == 'image':
            if 'image' in request.files:
                file = request.files['image']
                if file and file.filename:
                    if not allowed_file(file.filename):
                        flash('❌ Invalid file type. Allowed: JPG, PNG, GIF, WEBP', 'danger')
                        return redirect(url_for('admin.new_slider'))
                    
                    req = get_size_requirement('slider')
                    filename = secure_filename(file.filename)
                    temp_path = os.path.join('app/static/uploads/', filename)
                    file.save(temp_path)
                    
                    is_valid, message = validate_image_size(temp_path, req['w'], req['h'])
                    if is_valid:
                        image_file = f'/static/uploads/{filename}'
                        flash('✅ Image uploaded successfully!', 'success')
                    else:
                        os.remove(temp_path)
                        flash(message, 'danger')
                        return redirect(url_for('admin.new_slider'))
                else:
                    flash('❌ Please select an image', 'danger')
                    return redirect(url_for('admin.new_slider'))
        
        elif media_type == 'video':
            if 'video' in request.files:
                file = request.files['video']
                if file and file.filename:
                    if not file.filename.lower().endswith('.mp4'):
                        flash('❌ Only MP4 video format is allowed', 'danger')
                        return redirect(url_for('admin.new_slider'))
                    
                    # Check file size (max 10MB)
                    if file.content_length and file.content_length > 10 * 1024 * 1024:
                        flash('❌ Video file too large. Maximum size is 10MB', 'danger')
                        return redirect(url_for('admin.new_slider'))
                    
                    filename = secure_filename(file.filename)
                    temp_path = os.path.join('app/static/uploads/', filename)
                    file.save(temp_path)
                    
                    # Check video duration
                    import cv2
                    cap = cv2.VideoCapture(temp_path)
                    fps = cap.get(cv2.CAP_PROP_FPS)
                    frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
                    duration = frame_count / fps if fps > 0 else 0
                    cap.release()
                    
                    if duration > 10:
                        os.remove(temp_path)
                        flash(f'❌ Video duration is {duration:.1f} seconds. Maximum allowed is 10 seconds.', 'danger')
                        return redirect(url_for('admin.new_slider'))
                    
                    video_file = f'/static/uploads/{filename}'
                    flash(f'✅ Video uploaded! Duration: {duration:.1f} seconds (muted on website)', 'success')
                else:
                    flash('❌ Please select a video', 'danger')
                    return redirect(url_for('admin.new_slider'))
        
        slider = Slider(
            title=title,
            subtitle=subtitle,
            button_text=button_text,
            button_link=button_link,
            image_url=image_file,
            video_url=video_file,
            media_type=media_type,
            order=order,
            is_active=True
        )
        db.session.add(slider)
        db.session.commit()
        flash('✅ Slider added successfully!', 'success')
        return redirect(url_for('admin.sliders'))
    
    return render_template('admin/slider_form.html')


@admin_bp.route('/slider/edit/<int:slider_id>', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_slider(slider_id):
    slider = Slider.query.get_or_404(slider_id)
    
    if request.method == 'POST':
        slider.title = request.form.get('title')
        slider.subtitle = request.form.get('subtitle')
        slider.button_text = request.form.get('button_text')
        slider.button_link = request.form.get('button_link')
        slider.order = safe_int(request.form.get('order'), 0)
        slider.is_active = request.form.get('is_active') == 'on'
        media_type = request.form.get('media_type', 'image')
        slider.media_type = media_type
        
        # Handle Image Upload
        if media_type == 'image':
            if 'image' in request.files:
                file = request.files['image']
                if file and file.filename:
                    if not allowed_file(file.filename):
                        flash('❌ Invalid file type. Allowed: JPG, PNG, GIF, WEBP', 'danger')
                        return redirect(url_for('admin.edit_slider', slider_id=slider_id))
                    
                    req = get_size_requirement('slider')
                    filename = secure_filename(file.filename)
                    temp_path = os.path.join('app/static/uploads/', filename)
                    file.save(temp_path)
                    
                    is_valid, message = validate_image_size(temp_path, req['w'], req['h'])
                    if is_valid:
                        # Delete old image
                        if slider.image_url:
                            old_path = slider.image_url.replace('/static/uploads/', 'app/static/uploads/')
                            if os.path.exists(old_path):
                                os.remove(old_path)
                        slider.image_url = f'/static/uploads/{filename}'
                        slider.video_url = None
                        flash('✅ Image updated successfully!', 'success')
                    else:
                        os.remove(temp_path)
                        flash(message, 'danger')
                        return redirect(url_for('admin.edit_slider', slider_id=slider_id))
        
        # Handle Video Upload
        elif media_type == 'video':
            if 'video' in request.files:
                file = request.files['video']
                if file and file.filename:
                    if not file.filename.lower().endswith('.mp4'):
                        flash('❌ Only MP4 video format is allowed', 'danger')
                        return redirect(url_for('admin.edit_slider', slider_id=slider_id))
                    
                    filename = secure_filename(file.filename)
                    temp_path = os.path.join('app/static/uploads/', filename)
                    file.save(temp_path)
                    
                    # Check video duration
                    import cv2
                    cap = cv2.VideoCapture(temp_path)
                    fps = cap.get(cv2.CAP_PROP_FPS)
                    frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
                    duration = frame_count / fps if fps > 0 else 0
                    cap.release()
                    
                    if duration > 10:
                        os.remove(temp_path)
                        flash(f'❌ Video duration is {duration:.1f} seconds. Maximum allowed is 10 seconds.', 'danger')
                        return redirect(url_for('admin.edit_slider', slider_id=slider_id))
                    
                    # Delete old video
                    if slider.video_url:
                        old_path = slider.video_url.replace('/static/uploads/', 'app/static/uploads/')
                        if os.path.exists(old_path):
                            os.remove(old_path)
                    
                    slider.video_url = f'/static/uploads/{filename}'
                    slider.image_url = None
                    flash(f'✅ Video updated! Duration: {duration:.1f} seconds', 'success')
        
        db.session.commit()
        flash('✅ Slider updated successfully!', 'success')
        return redirect(url_for('admin.sliders'))
    
    return render_template('admin/slider_form.html', slider=slider)


@admin_bp.route('/slider/delete/<int:slider_id>')
@login_required
@admin_required
def delete_slider(slider_id):
    slider = Slider.query.get_or_404(slider_id)
    
    # Delete associated files
    if slider.image_url:
        image_path = slider.image_url.replace('/static/uploads/', 'app/static/uploads/')
        if os.path.exists(image_path):
            os.remove(image_path)
    
    if slider.video_url:
        video_path = slider.video_url.replace('/static/uploads/', 'app/static/uploads/')
        if os.path.exists(video_path):
            os.remove(video_path)
    
    db.session.delete(slider)
    db.session.commit()
    flash('✅ Slider deleted successfully!', 'success')
    return redirect(url_for('admin.sliders'))
    slider = Slider.query.get_or_404(slider_id)
    
    if request.method == 'POST':
        slider.title = request.form.get('title')
        slider.subtitle = request.form.get('subtitle')
        slider.button_text = request.form.get('button_text')
        slider.button_link = request.form.get('button_link')
        slider.order = safe_int(request.form.get('order'), 0)
        slider.is_active = request.form.get('is_active') == 'on'
        media_type = request.form.get('media_type', 'image')
        slider.media_type = media_type
        
        # Handle Image Upload
        if media_type == 'image':
            if 'image' in request.files:
                file = request.files['image']
                if file and file.filename:
                    if not allowed_file(file.filename):
                        flash('❌ Invalid file type. Allowed: JPG, PNG, GIF, WEBP', 'danger')
                        return redirect(url_for('admin.edit_slider', slider_id=slider_id))
                    
                    req = get_size_requirement('slider')
                    filename = secure_filename(file.filename)
                    temp_path = os.path.join('app/static/uploads/', filename)
                    file.save(temp_path)
                    
                    is_valid, message = validate_image_size(temp_path, req['w'], req['h'])
                    if is_valid:
                        # Delete old image if exists
                        if slider.image_url:
                            old_path = slider.image_url.replace('/static/uploads/', 'app/static/uploads/')
                            if os.path.exists(old_path):
                                os.remove(old_path)
                        slider.image_url = f'/static/uploads/{filename}'
                        slider.video_url = None
                        flash('✅ Image updated successfully!', 'success')
                    else:
                        os.remove(temp_path)
                        flash(message, 'danger')
                        return redirect(url_for('admin.edit_slider', slider_id=slider_id))
        
        # Handle Video Upload
        elif media_type == 'video':
            if 'video' in request.files:
                file = request.files['video']
                if file and file.filename:
                    if not file.filename.lower().endswith('.mp4'):
                        flash('❌ Only MP4 video format is allowed', 'danger')
                        return redirect(url_for('admin.edit_slider', slider_id=slider_id))
                    
                    filename = secure_filename(file.filename)
                    temp_path = os.path.join('app/static/uploads/', filename)
                    file.save(temp_path)
                    
                    # Check video duration
                    import cv2
                    cap = cv2.VideoCapture(temp_path)
                    fps = cap.get(cv2.CAP_PROP_FPS)
                    frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
                    duration = frame_count / fps if fps > 0 else 0
                    cap.release()
                    
                    if duration > 10:
                        os.remove(temp_path)
                        flash(f'❌ Video duration is {duration:.1f} seconds. Maximum allowed is 10 seconds.', 'danger')
                        return redirect(url_for('admin.edit_slider', slider_id=slider_id))
                    
                    # Delete old video if exists
                    if slider.video_url:
                        old_path = slider.video_url.replace('/static/uploads/', 'app/static/uploads/')
                        if os.path.exists(old_path):
                            os.remove(old_path)
                    
                    slider.video_url = f'/static/uploads/{filename}'
                    slider.image_url = None
                    flash(f'✅ Video updated! Duration: {duration:.1f} seconds', 'success')
        
        db.session.commit()
        flash('✅ Slider updated successfully!', 'success')
        return redirect(url_for('admin.sliders'))
    
    return render_template('admin/slider_form.html', slider=slider)

    slider = Slider.query.get_or_404(slider_id)
    
    if request.method == 'POST':
        slider.title = request.form.get('title')
        slider.subtitle = request.form.get('subtitle')
        slider.button_text = request.form.get('button_text')
        slider.button_link = request.form.get('button_link')
        
        # Safe order conversion
        order_value = request.form.get('order')
        slider.order = int(order_value) if order_value and order_value.isdigit() else 0
        
        slider.is_active = request.form.get('is_active') == 'on'
        
        if 'image' in request.files:
            file = request.files['image']
            if file and file.filename:
                if not allowed_file(file.filename):
                    flash('❌ Invalid file type! Allowed: JPG, PNG, GIF, WEBP. Image was NOT uploaded.', 'danger')
                    return redirect(url_for('admin.edit_slider', slider_id=slider_id))
                
                filename = secure_filename(file.filename)
                temp_path = os.path.join('app/static/uploads/', filename)
                file.save(temp_path)
                file.close()
                
                import time
                time.sleep(0.1)
                
                is_valid, message = validate_image_size(temp_path, 1920, 1080)
                
                if is_valid:
                    # Delete old image if exists (safely)
                    if slider.image_url:
                        old_path = slider.image_url.replace('/static/uploads/', 'app/static/uploads/')
                        try:
                            if os.path.exists(old_path):
                                os.remove(old_path)
                        except Exception as e:
                            print(f"Could not delete old image: {e}")
                    
                    slider.image_url = f'/static/uploads/{filename}'
                    flash(message, 'success')
                else:
                    # Safely delete the temp file
                    try:
                        if os.path.exists(temp_path):
                            os.remove(temp_path)
                    except Exception as e:
                        print(f"Could not delete file: {e}")
                    flash(message, 'danger')
                    return redirect(url_for('admin.edit_slider', slider_id=slider_id))
        
        db.session.commit()
        flash('Slider updated!', 'success')
        return redirect(url_for('admin.sliders'))
    
    return render_template('admin/slider_form.html', slider=slider)

# Page Sections Manager
@admin_bp.route('/sections')
@login_required
@admin_required
def sections():
    sections = PageSection.query.order_by(PageSection.order).all()
    return render_template('admin/sections.html', sections=sections)

@admin_bp.route('/section/order/up/<int:section_id>')
@login_required
@admin_required
def section_order_up(section_id):
    section = PageSection.query.get_or_404(section_id)
    
    # Get the section above (lower order number)
    above = PageSection.query.filter(PageSection.order < section.order).order_by(PageSection.order.desc()).first()
    
    if above:
        # Swap orders
        temp = section.order
        section.order = above.order
        above.order = temp
        db.session.commit()
        flash(f'✅ {section.title} moved up', 'success')
    else:
        flash(f'⚠️ {section.title} is already at the top', 'warning')
    
    return redirect(url_for('admin.sections'))

@admin_bp.route('/section/order/down/<int:section_id>')
@login_required
@admin_required
def section_order_down(section_id):
    section = PageSection.query.get_or_404(section_id)
    
    # Get the section below (higher order number)
    below = PageSection.query.filter(PageSection.order > section.order).order_by(PageSection.order.asc()).first()
    
    if below:
        # Swap orders
        temp = section.order
        section.order = below.order
        below.order = temp
        db.session.commit()
        flash(f'✅ {section.title} moved down', 'success')
    else:
        flash(f'⚠️ {section.title} is already at the bottom', 'warning')
    
    return redirect(url_for('admin.sections'))

@admin_bp.route('/section/toggle/<int:section_id>')
@login_required
@admin_required
def toggle_section(section_id):
    section = PageSection.query.get_or_404(section_id)
    section.is_active = not section.is_active
    db.session.commit()
    status = "shown" if section.is_active else "hidden"
    flash(f'{section.title} is now {status}!', 'success')
    return redirect(url_for('admin.sections'))

@admin_bp.route('/section/new', methods=['GET', 'POST'])
@login_required
@admin_required
def new_section():
    if request.method == 'POST':
        name = request.form.get('name')
        title = request.form.get('title')
        order = int(request.form.get('order', 0))
        is_active = request.form.get('is_active') == 'on'
        
        section = PageSection(
            name=name,
            title=title,
            order=order,
            is_active=is_active
        )
        db.session.add(section)
        db.session.commit()
        flash(f'Section "{title}" added!', 'success')
        return redirect(url_for('admin.sections'))
    
    return render_template('admin/section_form.html')

@admin_bp.route('/section/edit/<int:section_id>', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_section(section_id):
    section = PageSection.query.get_or_404(section_id)
    
    if request.method == 'POST':
        section.title = request.form.get('title')
        section.order = int(request.form.get('order', 0))
        section.is_active = request.form.get('is_active') == 'on'
        db.session.commit()
        flash(f'Section updated!', 'success')
        return redirect(url_for('admin.sections'))
    
    return render_template('admin/section_form.html', section=section)

@admin_bp.route('/section/delete/<int:section_id>')
@login_required
@admin_required
def delete_section(section_id):
    section = PageSection.query.get_or_404(section_id)
    name = section.title
    db.session.delete(section)
    db.session.commit()
    flash(f'Section "{name}" deleted!', 'success')
    return redirect(url_for('admin.sections'))
    section = PageSection.query.get_or_404(section_id)
    
    # Get the section below (with higher order number)
    below = PageSection.query.filter(PageSection.order > section.order).order_by(PageSection.order.asc()).first()
    
    if below:
        temp = section.order
        section.order = below.order
        below.order = temp
        db.session.commit()
        flash(f'✅ {section.title} moved down', 'success')
    else:
        flash(f'⚠️ {section.title} is already at the bottom', 'warning')
    
    return redirect(url_for('admin.sections'))

    section = PageSection.query.get_or_404(section_id)
    
    # Find the section with order = current order + 1
    below = PageSection.query.filter(PageSection.order == section.order + 1).first()
    
    if below:
        # Swap the order values
        section.order, below.order = below.order, section.order
        db.session.commit()
        flash(f'✅ {section.title} moved down', 'success')
    else:
        flash(f'⚠️ {section.title} is already at the bottom', 'warning')
    
    return redirect(url_for('admin.sections'))

    section = PageSection.query.get_or_404(section_id)
    
    # Find the section with order = section.order + 1
    below = PageSection.query.filter(PageSection.order == section.order + 1).first()
    
    if below:
        # Simple swap
        temp = section.order
        section.order = below.order
        below.order = temp
        db.session.commit()
        flash(f'✅ {section.title} moved down', 'success')
    else:
        flash(f'⚠️ {section.title} is already at the bottom', 'warning')
    
    return redirect(url_for('admin.sections'))
    section = PageSection.query.get_or_404(section_id)
    
    # Find the section with order = section.order + 1
    below = PageSection.query.filter(PageSection.order == section.order + 1).first()
    
    if below:
        # Swap the order values
        temp = section.order
        section.order = below.order
        below.order = temp
        db.session.commit()
        flash(f'✅ {section.title} moved down', 'success')
    else:
        flash(f'⚠️ {section.title} is already at the bottom', 'warning')
    
    return redirect(url_for('admin.sections'))
    section = PageSection.query.get_or_404(section_id)
    
    # Find the section below (with order + 1)
    below = PageSection.query.filter(PageSection.order == section.order + 1).first()
    
    if below:
        # Swap orders
        below.order, section.order = section.order, below.order
        db.session.commit()
        flash(f'✅ {section.title} moved down', 'success')
    else:
        flash(f'⚠️ {section.title} is already at the bottom', 'warning')
    
    return redirect(url_for('admin.sections'))

    section = PageSection.query.get_or_404(section_id)
    
    # Get all sections ordered by current order
    all_sections = PageSection.query.order_by(PageSection.order).all()
    
    # Find current index
    current_index = None
    for i, s in enumerate(all_sections):
        if s.id == section_id:
            current_index = i
            break
    
    # If not last, swap with next
    if current_index is not None and current_index < len(all_sections) - 1:
        # Swap orders
        next_section = all_sections[current_index + 1]
        temp_order = section.order
        section.order = next_section.order
        next_section.order = temp_order
        
        db.session.commit()
        flash(f'✅ {section.title} moved down', 'success')
    else:
        flash(f'⚠️ {section.title} is already at the bottom', 'warning')
    
    return redirect(url_for('admin.sections'))
    section = PageSection.query.get_or_404(section_id)
    
    # Simple increment (not swap)
    max_order = PageSection.query.count()
    if section.order < max_order:
        section.order = section.order + 1
        db.session.commit()
        
        # Reorder all sections to maintain sequence
        all_sections = PageSection.query.order_by(PageSection.order).all()
        for idx, s in enumerate(all_sections, start=1):
            s.order = idx
        db.session.commit()
        
        flash(f'✅ {section.title} moved down', 'success')
    else:
        flash(f'⚠️ {section.title} is already at the bottom', 'warning')
    
    return redirect(url_for('admin.sections'))
    section = PageSection.query.get_or_404(section_id)
    
    # Find the section below (with higher order number)
    next_section = PageSection.query.filter(PageSection.order > section.order).order_by(PageSection.order.asc()).first()
    
    if next_section:
        # Swap the order values
        current_order = section.order
        section.order = next_section.order
        next_section.order = current_order
        db.session.commit()
        flash(f'✅ {section.title} moved down', 'success')
    else:
        flash(f'⚠️ {section.title} is already at the bottom', 'warning')
    
    return redirect(url_for('admin.sections'))
    section = PageSection.query.get_or_404(section_id)
    
    # Find the section with lower order (higher number)
    next_section = PageSection.query.filter(PageSection.order > section.order).order_by(PageSection.order.asc()).first()
    
    if next_section:
        # Swap orders
        temp_order = section.order
        section.order = next_section.order
        next_section.order = temp_order
        db.session.commit()
        flash(f'✅ {section.title} moved down', 'success')
    else:
        flash('⚠️ This section is already at the bottom', 'warning')
    
    return redirect(url_for('admin.sections'))
# Page Manager
# Page Manager
# @admin_bp.route('/pages')
# @login_required
# @admin_required
# def pages():
#     pages = Page.query.order_by(Page.order).all()
#     return render_template('admin/pages.html', pages=pages)

# @admin_bp.route('/page/new', methods=['GET', 'POST'])
# @login_required
# @admin_required
# def new_page():
#     if request.method == 'POST':
#         name = request.form.get('name')
#         title = request.form.get('title')
#         content = request.form.get('content')
#         meta_description = request.form.get('meta_description')
#         order = int(request.form.get('order', 0))
#         is_active = request.form.get('is_active') == 'on'
#         show_in_menu = request.form.get('show_in_menu') == 'on'
        
#         # Check if page name already exists
#         existing = Page.query.filter_by(name=name).first()
#         if existing:
#             flash(f'Page with name "{name}" already exists!', 'danger')
#             return redirect(url_for('admin.new_page'))
        
#         page = Page(
#             name=name,
#             title=title,
#             content=content,
#             meta_description=meta_description,
#             order=order,
#             is_active=is_active,
#             show_in_menu=show_in_menu
#         )
#         db.session.add(page)
#         db.session.commit()
#         flash(f'Page "{title}" created successfully!', 'success')
#         return redirect(url_for('admin.pages'))
    
#     return render_template('admin/page_form.html')

# @admin_bp.route('/page/edit/<int:page_id>', methods=['GET', 'POST'])
# @login_required
# @admin_required
# def edit_page(page_id):
#     page = Page.query.get_or_404(page_id)
    
#     if request.method == 'POST':
#         page.title = request.form.get('title')
#         page.content = request.form.get('content')
#         page.meta_description = request.form.get('meta_description')
#         page.order = int(request.form.get('order', 0))
#         page.is_active = request.form.get('is_active') == 'on'
#         page.show_in_menu = request.form.get('show_in_menu') == 'on'
#         db.session.commit()
#         flash(f'Page "{page.title}" updated!', 'success')
#         return redirect(url_for('admin.pages'))
    
#     return render_template('admin/page_form.html', page=page)

# @admin_bp.route('/page/toggle/<int:page_id>')
# @login_required
# @admin_required
# def toggle_page(page_id):
#     page = Page.query.get_or_404(page_id)
#     page.is_active = not page.is_active
#     db.session.commit()
#     status = "activated" if page.is_active else "deactivated"
#     flash(f'Page "{page.title}" {status}!', 'success')
#     return redirect(url_for('admin.pages'))

# @admin_bp.route('/page/delete/<int:page_id>')
# @login_required
# @admin_required
# def delete_page(page_id):
#     page = Page.query.get_or_404(page_id)
#     name = page.title
#     db.session.delete(page)
#     db.session.commit()
#     flash(f'Page "{name}" deleted!', 'success')
#     return redirect(url_for('admin.pages'))

# @admin_bp.route('/page/order/up/<int:page_id>')
# @login_required
# @admin_required
# def page_order_up(page_id):
#     page = Page.query.get_or_404(page_id)
    
#     # Find page with higher order (lower number)
#     above = Page.query.filter(Page.order < page.order).order_by(Page.order.desc()).first()
    
#     if above:
#         temp = page.order
#         page.order = above.order
#         above.order = temp
#         db.session.commit()
#         flash(f'✅ {page.title} moved up', 'success')
#     else:
#         flash(f'⚠️ {page.title} is already at the top', 'warning')
    
#     return redirect(url_for('admin.pages'))

# @admin_bp.route('/page/order/down/<int:page_id>')
# @login_required
# @admin_required
# def page_order_down(page_id):
#     page = Page.query.get_or_404(page_id)
    
#     # Find page with lower order (higher number)
#     below = Page.query.filter(Page.order > page.order).order_by(Page.order.asc()).first()
    
#     if below:
#         temp = page.order
#         page.order = below.order
#         below.order = temp
#         db.session.commit()
#         flash(f'✅ {page.title} moved down', 'success')
#     else:
#         flash(f'⚠️ {page.title} is already at the bottom', 'warning')
    
#     return redirect(url_for('admin.pages'))
#     page = Page.query.get_or_404(page_id)
#     db.session.delete(page)
#     db.session.commit()
#     flash('Page deleted!', 'success')
#     return redirect(url_for('admin.pages'))

# Student Management

# Validation functions for Student form
def validate_phone_student(phone):
    """Validate Pakistani phone number (11 digits)"""
    if not phone:
        return True, ""  # Phone is optional
    if not re.match(r'^[0-9]{11}$', phone):
        return False, "Phone number must be exactly 11 digits (e.g., 03001234567)"
    return True, ""

def validate_cnic_student(cnic):
    """Validate CNIC (13 digits)"""
    if not cnic:
        return True, ""  # CNIC is optional
    if not re.match(r'^[0-9]{13}$', cnic):
        return False, "CNIC must be exactly 13 digits"
    return True, ""

def validate_name_student(name, field_name="Name"):
    """Validate name (letters and spaces only)"""
    if not name:
        return False, f"{field_name} is required"
    if not re.match(r'^[A-Za-z\s]{2,100}$', name):
        return False, f"{field_name} must contain only letters and spaces"
    return True, ""

@admin_bp.route('/students')
@login_required
@admin_required
def students():
    return render_template('admin/students.html')


# ── Student JSON API ──────────────────────────────────────────────────────────

def _student_to_dict(s):
    return {
        'id':                   s.id,
        'student_id':           s.student_id,
        'full_name':            s.full_name,
        'gender':               s.gender or '',
        'date_of_birth':        s.date_of_birth.strftime('%Y-%m-%d') if s.date_of_birth else '',
        'b_form_id':            s.b_form_id or '',
        'admission_date':       s.admission_date.strftime('%Y-%m-%d') if s.admission_date else '',
        'joining_date':         s.joining_date.strftime('%Y-%m-%d') if s.joining_date else '',
        'blood_group':          s.blood_group or '',
        'address':              s.address or '',
        'father_name':          s.father_name or '',
        'father_cnic':          s.father_cnic or '',
        'father_death_date':    s.father_death_date.strftime('%Y-%m-%d') if s.father_death_date else '',
        'mother_name':          s.mother_name or '',
        'mother_cnic':          s.mother_cnic or '',
        'mother_status':        s.mother_status or '',
        'guardian_name':        s.guardian_name or '',
        'guardian_cnic':        s.guardian_cnic or '',
        'guardian_contact':     s.guardian_contact or '',
        'reference_person':     s.reference_person or '',
        'reference_cnic':       s.reference_cnic or '',
        'referrer_contact':     s.referrer_contact or '',
        'class_at_joining':     s.class_at_joining or '',
        'current_class':        s.current_class or '',
        'current_status':       s.current_status or '',
        'is_khudi_school_student': bool(s.is_khudi_school_student),
        'notes':                s.notes or '',
        'picture':              s.picture or '',
        'b_form_doc':           s.b_form_doc or '',
        'mother_cnic_doc':      s.mother_cnic_doc or '',
        'death_certificate':    s.death_certificate or '',
        'affidavit':            s.affidavit or '',
        'documents_pdf':        s.documents_pdf or '',
        'documents_checklist':  s.documents_checklist or '',
        'created_at':           s.created_at.strftime('%Y-%m-%d') if s.created_at else '',
    }

@admin_bp.route('/api/students', methods=['GET'])
@login_required
@admin_required
def api_get_students():
    from flask import jsonify as json_resp
    search = request.args.get('search', '').strip()
    query = Student.query
    if search:
        p = f'%{search}%'
        query = query.filter(
            or_(
                Student.student_id.ilike(p),
                Student.full_name.ilike(p),
                Student.father_name.ilike(p),
                Student.mother_name.ilike(p),
                Student.current_class.ilike(p),
            )
        )
    students_list = query.order_by(Student.created_at.desc()).all()
    return json_resp([_student_to_dict(s) for s in students_list])

@admin_bp.route('/api/students/<int:student_db_id>', methods=['PUT'])
@login_required
@admin_required
def api_update_student(student_db_id):
    from flask import jsonify as json_resp
    student = Student.query.get_or_404(student_db_id)

    # Support both multipart/form-data (used by the edit modal, so it can
    # also carry files) and plain JSON (kept for backward compatibility
    # with any other caller of this endpoint).
    if request.content_type and 'multipart/form-data' in request.content_type:
        data = request.form
    else:
        data = request.get_json() or {}
        if not data:
            return json_resp({'error': 'No data provided'}), 400

    from datetime import date as _date
    def parse_date(val):
        if val:
            try: return datetime.strptime(val, '%Y-%m-%d').date()
            except: return None
        return None

    student.full_name           = data.get('full_name', student.full_name)
    student.gender              = data.get('gender', student.gender)
    student.date_of_birth       = parse_date(data.get('date_of_birth')) or student.date_of_birth
    student.b_form_id           = data.get('b_form_id', student.b_form_id)
    student.admission_date      = parse_date(data.get('admission_date')) or student.admission_date
    student.joining_date        = parse_date(data.get('joining_date')) or student.joining_date
    student.blood_group         = data.get('blood_group', student.blood_group)
    student.address             = data.get('address', student.address)
    student.father_name         = data.get('father_name', student.father_name)
    student.father_cnic         = data.get('father_cnic', student.father_cnic)
    student.father_death_date   = parse_date(data.get('father_death_date'))
    student.mother_name         = data.get('mother_name', student.mother_name)
    student.mother_cnic         = data.get('mother_cnic', student.mother_cnic)
    student.mother_status       = data.get('mother_status', student.mother_status)
    student.guardian_name       = data.get('guardian_name', student.guardian_name)
    student.guardian_cnic       = data.get('guardian_cnic', student.guardian_cnic)
    student.guardian_contact    = data.get('guardian_contact', student.guardian_contact)
    student.reference_person    = data.get('reference_person', student.reference_person)
    student.reference_cnic      = data.get('reference_cnic', student.reference_cnic)
    student.referrer_contact    = data.get('referrer_contact', student.referrer_contact)
    student.class_at_joining    = data.get('class_at_joining', student.class_at_joining)
    student.current_class       = data.get('current_class', student.current_class)
    student.current_status      = data.get('current_status', student.current_status)
    student.notes               = data.get('notes', student.notes)

    # Update the document checklist (guidance only, whitelisted keys).
    if request.content_type and 'multipart/form-data' in request.content_type:
        if 'document_checklist' in request.form or request.form.getlist('document_checklist'):
            student.documents_checklist = parse_document_checklist(request.form)
    elif 'documents_checklist' in data:
        raw = data.get('documents_checklist')
        items = raw.split(',') if isinstance(raw, str) else (raw or [])
        valid = [i.strip() for i in items if i.strip() in _VALID_CHECKLIST_KEYS]
        student.documents_checklist = ','.join(valid) if valid else None

    # Handle photo/document replacement (only present when this request came
    # from the edit modal as multipart/form-data). Each field: if a new file
    # was chosen, save it under a unique name and remove the old file from
    # disk so replacing a document doesn't leave the previous one orphaned.
    # documents_pdf is PDF-only; the rest (photo + legacy per-document
    # fields, kept for older records) are image-only, matching how they
    # were validated when originally uploaded.
    for doc_field in ('picture', 'documents_pdf', 'b_form_doc', 'mother_cnic_doc', 'death_certificate', 'affidavit'):
        if doc_field in request.files:
            validator = allowed_pdf_file if doc_field == 'documents_pdf' else allowed_file
            new_filename = save_student_upload(request.files[doc_field], validator=validator)
            if new_filename:
                old_filename = getattr(student, doc_field)
                setattr(student, doc_field, new_filename)
                if old_filename:
                    delete_student_upload(old_filename)

    db.session.commit()
    return json_resp({'message': 'Student updated successfully', 'student': _student_to_dict(student)})

@admin_bp.route('/api/students/<int:student_db_id>', methods=['DELETE'])
@login_required
@admin_required
def api_delete_student(student_db_id):
    from flask import jsonify as json_resp
    student = Student.query.get_or_404(student_db_id)
    for doc_field in ('picture', 'documents_pdf', 'b_form_doc', 'mother_cnic_doc', 'death_certificate', 'affidavit'):
        delete_student_upload(getattr(student, doc_field, None))
    db.session.delete(student)
    db.session.commit()
    return json_resp({'message': 'Student deleted successfully'})

@admin_bp.route('/api/students/stats', methods=['GET'])
@login_required
@admin_required
def api_student_stats():
    from flask import jsonify as json_resp
    total    = Student.query.count()
    male     = Student.query.filter_by(gender='Male').count()
    female   = Student.query.filter_by(gender='Female').count()
    today    = datetime.utcnow().date()
    new_today = Student.query.filter(
        db.func.date(Student.created_at) == today
    ).count()
    return json_resp({'total': total, 'male': male, 'female': female, 'new_today': new_today})

STUDENT_UPLOAD_FOLDER = 'app/static/uploads/'

# Whitelist of valid document-checklist keys, used both to render the
# checklist and to sanitize what gets saved to documents_checklist.
STUDENT_DOCUMENT_CHECKLIST_ITEMS = [
    ('b_form', "Student B-Form"),
    ('guardian_cnic', "Mother/Guardian CNIC"),
    ('father_cnic', "Father's CNIC (if applicable)"),
    ('death_certificate', "Death Certificate (if applicable)"),
    ('affidavit', "Affidavit (if applicable)"),
    ('disability_certificate', "Disability Certificate (if applicable)"),
    ('other', "Any other required supporting documents"),
]
_VALID_CHECKLIST_KEYS = {key for key, _ in STUDENT_DOCUMENT_CHECKLIST_ITEMS}


def parse_document_checklist(form):
    """Read the submitted checklist checkboxes and return a clean,
    whitelisted comma-separated string safe to store in the database."""
    submitted = form.getlist('document_checklist')
    valid = [item for item in submitted if item in _VALID_CHECKLIST_KEYS]
    return ','.join(valid) if valid else None


def save_student_upload(file, upload_folder=STUDENT_UPLOAD_FOLDER, validator=None):
    """
    Save an uploaded student file (photo or document) under a unique
    filename so two uploads with the same original name never overwrite
    each other, and so old files are safe to look up and remove later.
    `validator` defaults to the image-only check (allowed_file); pass
    allowed_pdf_file for the combined documents PDF upload.
    Returns the stored filename, or None if nothing valid was uploaded.
    """
    check = validator or allowed_file
    if not file or not file.filename or not check(file.filename):
        return None
    original_name = secure_filename(file.filename)
    unique_name = f"{uuid.uuid4().hex[:12]}_{original_name}"
    file.save(os.path.join(upload_folder, unique_name))
    return unique_name


def delete_student_upload(filename, upload_folder=STUDENT_UPLOAD_FOLDER):
    """Remove a previously saved student file from disk, if it exists."""
    if not filename:
        return
    try:
        file_path = os.path.join(upload_folder, filename)
        if os.path.isfile(file_path):
            os.remove(file_path)
    except OSError:
        # Never let a missing/locked file block the surrounding request
        pass


@admin_bp.route('/student/new', methods=['GET', 'POST'])
@login_required
@admin_required
def new_student():
    if request.method == 'POST':
        errors = {}

        # Validate Full Name
        full_name = request.form.get('full_name', '').strip()
        is_valid, msg = validate_name_student(full_name, "Full Name")
        if not is_valid:
            errors['full_name'] = msg

        # Validate Guardian Contact (Phone)
        guardian_contact = request.form.get('guardian_contact', '').strip()
        if guardian_contact:
            is_valid, msg = validate_phone_student(guardian_contact)
            if not is_valid:
                errors['guardian_contact'] = msg

        # Validate Referrer Contact (Phone)
        referrer_contact = request.form.get('referrer_contact', '').strip()
        if referrer_contact:
            is_valid, msg = validate_phone_student(referrer_contact)
            if not is_valid:
                errors['referrer_contact'] = msg

        # Validate Father CNIC
        father_cnic = request.form.get('father_cnic', '').strip()
        if father_cnic:
            is_valid, msg = validate_cnic_student(father_cnic)
            if not is_valid:
                errors['father_cnic'] = msg

        # Validate Mother CNIC
        mother_cnic = request.form.get('mother_cnic', '').strip()
        if mother_cnic:
            is_valid, msg = validate_cnic_student(mother_cnic)
            if not is_valid:
                errors['mother_cnic'] = msg

        # Validate Guardian CNIC
        guardian_cnic = request.form.get('guardian_cnic', '').strip()
        if guardian_cnic:
            is_valid, msg = validate_cnic_student(guardian_cnic)
            if not is_valid:
                errors['guardian_cnic'] = msg

        # Validate Reference CNIC
        reference_cnic = request.form.get('reference_cnic', '').strip()
        if reference_cnic:
            is_valid, msg = validate_cnic_student(reference_cnic)
            if not is_valid:
                errors['reference_cnic'] = msg

        # Parse the date fields up front (needed both for saving on success
        # and for re-showing the form filled in on failure).
        def _parse_date(field_name):
            raw = request.form.get(field_name)
            if raw:
                try:
                    return datetime.strptime(raw, '%Y-%m-%d')
                except ValueError:
                    return None
            return None

        admission_date = _parse_date('admission_date')
        joining_date = _parse_date('joining_date')
        date_of_birth = _parse_date('date_of_birth')
        father_death_date = _parse_date('father_death_date')
        class_at_joining = request.form.get('class_at_joining')
        current_class = request.form.get('current_class')

        # Build (but do not save) a Student object holding everything the
        # admin typed, so if validation fails we can show the form again
        # with all of it still filled in — nothing has to be retyped.
        # Files are intentionally left off: browsers never let a page
        # re-populate a file input for security reasons, so a photo or
        # document the admin picked will need to be picked again either
        # way — that part is a hard browser limitation, not something any
        # website can preserve.
        unsaved_student = Student(
            student_id=request.form.get('student_id'),
            b_form_id=request.form.get('b_form_id'),
            full_name=full_name,
            gender=request.form.get('gender'),
            date_of_birth=date_of_birth,
            address=request.form.get('address'),
            father_name=request.form.get('father_name'),
            father_cnic=father_cnic,
            father_death_date=father_death_date,
            mother_name=request.form.get('mother_name'),
            mother_cnic=mother_cnic,
            mother_status=request.form.get('mother_status'),
            guardian_name=request.form.get('guardian_name'),
            guardian_cnic=guardian_cnic,
            guardian_contact=guardian_contact,
            admission_date=admission_date,
            joining_date=joining_date,
            class_at_joining=class_at_joining,
            current_class=current_class,
            blood_group=request.form.get('blood_group'),
            reference_person=request.form.get('reference_person'),
            reference_cnic=reference_cnic,
            referrer_contact=referrer_contact,
            is_khudi_school_student=request.form.get('is_khudi_school_student') == 'on',
            current_status=request.form.get('current_status', 'Active'),
            notes=request.form.get('notes'),
            documents_checklist=parse_document_checklist(request.form),
        )

        # If validation errors exist, show them without losing anything
        # the admin already typed in.
        if errors:
            for field, msg in errors.items():
                flash(msg, 'danger')
            return render_template('admin/student_form.html', student=unsaved_student, is_new_attempt=True), 400

        # Generate unique student ID if not provided
        student_id = request.form.get('student_id')
        if not student_id:
            import random
            import string
            while True:
                year = datetime.now().year
                random_num = ''.join(random.choices(string.digits, k=4))
                new_id = f"STU-{year}-{random_num}"
                existing = Student.query.filter_by(student_id=new_id).first()
                if not existing:
                    student_id = new_id
                    break
        else:
            existing = Student.query.filter_by(student_id=student_id).first()
            if existing:
                flash(f'❌ Student ID "{student_id}" already exists!', 'danger')
                unsaved_student.student_id = None
                return render_template('admin/student_form.html', student=unsaved_student, is_new_attempt=True), 400

        # Handle picture upload (unique filename avoids overwriting another student's photo)
        picture_file = None
        if 'picture' in request.files:
            picture_file = save_student_upload(request.files['picture'])

        # Handle combined student documents upload (single PDF containing
        # B-Form, CNIC copies, etc. — replaces the old separate per-document
        # uploads). Unique filename avoids overwriting another student's file.
        documents_pdf = None
        if 'documents_pdf' in request.files:
            documents_pdf = save_student_upload(request.files['documents_pdf'], validator=allowed_pdf_file)

        documents_checklist = parse_document_checklist(request.form)

        # Create student record
        student = Student(
            student_id=student_id,
            b_form_id=request.form.get('b_form_id'),
            full_name=full_name,
            gender=request.form.get('gender'),
            date_of_birth=date_of_birth,
            address=request.form.get('address'),
            father_name=request.form.get('father_name'),
            father_cnic=father_cnic,
            father_death_date=father_death_date,
            mother_name=request.form.get('mother_name'),
            mother_cnic=mother_cnic,
            mother_status=request.form.get('mother_status'),
            guardian_name=request.form.get('guardian_name'),
            guardian_cnic=guardian_cnic,
            guardian_contact=guardian_contact,
            admission_date=admission_date,
            joining_date=joining_date,
            class_at_joining=class_at_joining,
            current_class=current_class,
            blood_group=request.form.get('blood_group'),
            reference_person=request.form.get('reference_person'),
            reference_cnic=reference_cnic,
            referrer_contact=referrer_contact,
            is_khudi_school_student=request.form.get('is_khudi_school_student') == 'on',
            current_status=request.form.get('current_status', 'Active'),
            notes=request.form.get('notes'),
            picture=picture_file,
            documents_pdf=documents_pdf,
            documents_checklist=documents_checklist
        )

        try:
            db.session.add(student)
            db.session.commit()
            flash(f'✅ Student "{student.full_name}" added successfully! (ID: {student.student_id})', 'success')
            return redirect(url_for('admin.students'))
        except Exception as e:
            db.session.rollback()
            if 'UNIQUE constraint failed' in str(e):
                flash('❌ Student ID already exists. Please try again.', 'danger')
            else:
                flash(f'❌ Error saving student: {str(e)}', 'danger')
            unsaved_student.student_id = None
            return render_template('admin/student_form.html', student=unsaved_student, is_new_attempt=True), 400

    return render_template('admin/student_form.html', student=None)

@admin_bp.route('/student/delete/<int:student_id>')
@login_required
@admin_required
def delete_student(student_id):
    student = Student.query.get_or_404(student_id)
    name = student.full_name

    # Remove any files this student had on disk so deleting a record also
    # frees up the disk quota instead of leaving orphaned uploads behind.
    for doc_field in ('picture', 'documents_pdf', 'b_form_doc', 'mother_cnic_doc', 'death_certificate', 'affidavit'):
        delete_student_upload(getattr(student, doc_field, None))

    db.session.delete(student)
    db.session.commit()
    flash(f'✅ Student "{name}" deleted!', 'success')
    return redirect(url_for('admin.students'))

@admin_bp.route('/student/view/<int:student_id>')
@login_required
@admin_required
def view_student(student_id):
    student = Student.query.get_or_404(student_id)
    return render_template('admin/student_view.html', student=student)


@admin_bp.route('/expenses', methods=['GET', 'POST'])
@login_required
@admin_required
def expenses():
    projects = Project.query.order_by(Project.title.asc()).all()
    project_titles = {project.title for project in projects}

    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        category = request.form.get('category', 'General').strip() or 'General'
        paid_by = request.form.get('paid_by', '').strip()
        market = request.form.get('market', '').strip()
        bill_number = request.form.get('bill_number', '').strip()
        project_name = request.form.get('project_name', '').strip()
        amount_raw = request.form.get('amount', '').strip()
        expense_date_raw = request.form.get('expense_date', '').strip()
        notes = request.form.get('notes', '').strip()

        if not title:
            flash('Expense title is required.', 'danger')
            return redirect(url_for('admin.expenses'))
        if not paid_by:
            flash('Please enter who paid the bill.', 'danger')
            return redirect(url_for('admin.expenses'))
        if not market:
            flash('Please enter market/vendor name.', 'danger')
            return redirect(url_for('admin.expenses'))
        if not bill_number:
            flash('Bill number is required.', 'danger')
            return redirect(url_for('admin.expenses'))
        if not project_name:
            flash('Please enter the related project.', 'danger')
            return redirect(url_for('admin.expenses'))
        if project_name not in project_titles:
            flash('Please select a valid project from the dropdown.', 'danger')
            return redirect(url_for('admin.expenses'))

        try:
            amount = float(amount_raw)
            if amount <= 0:
                raise ValueError
        except (TypeError, ValueError):
            flash('Please enter a valid amount greater than zero.', 'danger')
            return redirect(url_for('admin.expenses'))

        try:
            expense_date = datetime.strptime(expense_date_raw, '%Y-%m-%d').date() if expense_date_raw else datetime.utcnow().date()
        except ValueError:
            flash('Please enter a valid expense date.', 'danger')
            return redirect(url_for('admin.expenses'))

        expense = Expense(
            title=title,
            category=category,
            paid_by=paid_by,
            market=market,
            bill_number=bill_number,
            project_name=project_name,
            amount=amount,
            expense_date=expense_date,
            notes=notes or None
        )
        db.session.add(expense)
        db.session.commit()
        flash('Expense added successfully.', 'success')
        return redirect(url_for('admin.expenses'))

    page = request.args.get('page', 1, type=int)
    search_query = request.args.get('q', '', type=str).strip()
    per_page = 10
    expenses_query = Expense.query
    if search_query:
        search_pattern = f"%{search_query}%"
        expenses_query = expenses_query.filter(
            or_(
                Expense.title.ilike(search_pattern),
                Expense.category.ilike(search_pattern),
                Expense.paid_by.ilike(search_pattern),
                Expense.market.ilike(search_pattern),
                Expense.bill_number.ilike(search_pattern),
                Expense.project_name.ilike(search_pattern),
                Expense.notes.ilike(search_pattern),
            )
        )

    pagination = expenses_query.order_by(Expense.expense_date.desc(), Expense.created_at.desc()).paginate(
        page=page,
        per_page=per_page,
        error_out=False,
    )

    total_expenses = db.session.query(func.coalesce(func.sum(Expense.amount), 0.0)).scalar() or 0.0
    current_month_start = datetime.utcnow().replace(day=1, hour=0, minute=0, second=0, microsecond=0).date()
    month_expenses = (
        db.session.query(func.coalesce(func.sum(Expense.amount), 0.0))
        .filter(Expense.expense_date >= current_month_start)
        .scalar()
        or 0.0
    )

    return render_template(
        'admin/expenses.html',
        expenses=pagination.items,
        pagination=pagination,
        total_expenses=total_expenses,
        month_expenses=month_expenses,
        projects=projects,
        search_query=search_query,
    )


@admin_bp.route('/expenses/delete/<int:expense_id>', methods=['POST'])
@login_required
@admin_required
def delete_expense(expense_id):
    expense = Expense.query.get_or_404(expense_id)
    db.session.delete(expense)
    db.session.commit()
    flash('Expense deleted.', 'success')
    return redirect(url_for('admin.expenses'))


@admin_bp.route('/messages')
@login_required
@admin_required
def admin_messages():
    from app.models import ContactMessage
    messages = ContactMessage.query.order_by(ContactMessage.created_at.desc()).all()
    return render_template('admin/messages.html', messages=messages)

@admin_bp.route('/messages/<int:id>/read')
@login_required
@admin_required
def mark_message_read(id):
    from app.models import ContactMessage
    msg = ContactMessage.query.get_or_404(id)
    msg.is_read = True
    db.session.commit()
    flash('Message marked as read.', 'success')
    return redirect(url_for('admin.admin_messages'))

@admin_bp.route('/messages/<int:id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_message(id):
    from app.models import ContactMessage
    msg = ContactMessage.query.get_or_404(id)
    db.session.delete(msg)
    db.session.commit()
    flash('Message deleted.', 'success')
    return redirect(url_for('admin.admin_messages'))


@admin_bp.route('/newsletter')
@login_required
@admin_required
def newsletter():
    from app.models import Newsletter
    subscribers = Newsletter.query.order_by(Newsletter.subscribed_at.desc()).all()
    return render_template('admin/newsletter.html', subscribers=subscribers)

@admin_bp.route('/newsletter/delete/<int:sub_id>', methods=['GET', 'POST'])
@login_required
@admin_required
def delete_subscriber(sub_id):
    from app.models import Newsletter
    sub = Newsletter.query.get_or_404(sub_id)
    db.session.delete(sub)
    db.session.commit()
    flash('Subscriber deleted!', 'success')
    return redirect(url_for('admin.newsletter'))