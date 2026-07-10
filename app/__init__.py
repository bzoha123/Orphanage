from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager
from flask_mail import Mail
from config import Config

db = SQLAlchemy()
migrate = Migrate()
login_manager = LoginManager()
mail = Mail()

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    mail.init_app(app)
    
    login_manager.login_view = 'auth.login'
    login_manager.login_message_category = 'info'
    
    from app.routes import auth, main, admin
    app.register_blueprint(auth.auth_bp)
    app.register_blueprint(main.main_bp)
    app.register_blueprint(admin.admin_bp, url_prefix='/admin')
    
    # APP-LEVEL CONTEXT PROCESSOR - Available everywhere
    @app.context_processor
    def utility_processor():
        from app.models import Project, Page
        def get_all_projects():
            try:
                return Project.query.filter_by(status='active').order_by(Project.id).all()
            except:
                return []
        def get_dynamic_pages():
            try:
                return Page.query.filter_by(is_active=True, show_in_menu=True).order_by(Page.order).all()
            except:
                return []
        return dict(get_all_projects=get_all_projects, get_dynamic_pages=get_dynamic_pages)
    
    return app
