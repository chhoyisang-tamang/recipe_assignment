# ============================================================
# 🍽️  FlavourShare — Recipe Sharing Platform
# Flask Backend | SQLAlchemy | Session Auth
# ============================================================

from flask import (Flask, render_template, redirect, url_for,
                   flash, request, session, jsonify)
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
from functools import wraps
import os

# ── App & Config ─────────────────────────────────────────────
app = Flask(__name__)
app.config['SECRET_KEY'] = 'flavourshare-secret-2024-change-in-prod'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///flavourshare.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# ── Jinja Globals ─────────────────────────────────────────────
CATEGORY_EMOJI = {
    'Breakfast': '🥞', 'Lunch': '🥗', 'Dinner': '🍝',
    'Desserts': '🍰', 'Snacks': '🍿', 'Beverages': '☕',
    'Salads': '🥗', 'Soups': '🍲', 'Appetizers': '🥙', 'Other': '🍽️'
}
RECIPE_CATEGORIES = list(CATEGORY_EMOJI.keys())
DIFFICULTY_LEVELS = ['Easy', 'Medium', 'Hard']
SKILL_LEVELS      = ['Beginner', 'Intermediate', 'Advanced', 'Expert']
TECH_CATEGORIES   = ['Equipment', 'Appliance', 'Tool', 'Gadget', 'Other']

app.jinja_env.globals['CATEGORY_EMOJI'] = CATEGORY_EMOJI


# ============================================================
# DATABASE MODELS
# ============================================================

class User(db.Model):
    __tablename__ = 'users'
    id            = db.Column(db.Integer, primary_key=True)
    username      = db.Column(db.String(80), unique=True, nullable=False)
    email         = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    bio           = db.Column(db.Text, default='')
    created_at    = db.Column(db.DateTime, default=datetime.utcnow)

    recipes      = db.relationship('Recipe',     backref='author', lazy=True, cascade='all, delete-orphan')
    skills       = db.relationship('Skill',      backref='user',   lazy=True, cascade='all, delete-orphan')
    technologies = db.relationship('Technology', backref='user',   lazy=True, cascade='all, delete-orphan')

    def set_password(self, pw):   self.password_hash = generate_password_hash(pw)
    def check_password(self, pw): return check_password_hash(self.password_hash, pw)
    def __repr__(self):           return f'<User {self.username}>'


class Recipe(db.Model):
    __tablename__ = 'recipes'
    id           = db.Column(db.Integer, primary_key=True)
    title        = db.Column(db.String(200), nullable=False)
    description  = db.Column(db.Text,        nullable=False)
    ingredients  = db.Column(db.Text,        nullable=False)
    instructions = db.Column(db.Text,        nullable=False)
    prep_time    = db.Column(db.Integer,     default=0)
    cook_time    = db.Column(db.Integer,     default=0)
    servings     = db.Column(db.Integer,     default=4)
    difficulty   = db.Column(db.String(20),  default='Medium')
    category     = db.Column(db.String(50),  default='Other')
    image_url    = db.Column(db.String(300), default='')
    is_public    = db.Column(db.Boolean,     default=True)
    created_at   = db.Column(db.DateTime,    default=datetime.utcnow)
    updated_at   = db.Column(db.DateTime,    default=datetime.utcnow, onupdate=datetime.utcnow)
    user_id      = db.Column(db.Integer,     db.ForeignKey('users.id'), nullable=False)

    def total_time(self): return self.prep_time + self.cook_time
    def __repr__(self):   return f'<Recipe {self.title}>'


class Skill(db.Model):
    __tablename__ = 'skills'
    id          = db.Column(db.Integer,    primary_key=True)
    name        = db.Column(db.String(100), nullable=False)
    level       = db.Column(db.String(20),  default='Beginner')
    description = db.Column(db.Text,        default='')
    created_at  = db.Column(db.DateTime,    default=datetime.utcnow)
    user_id     = db.Column(db.Integer,     db.ForeignKey('users.id'), nullable=False)


class Technology(db.Model):
    __tablename__ = 'technologies'
    id          = db.Column(db.Integer,    primary_key=True)
    name        = db.Column(db.String(100), nullable=False)
    category    = db.Column(db.String(50),  default='Equipment')
    description = db.Column(db.Text,        default='')
    icon        = db.Column(db.String(10),  default='🍳')
    created_at  = db.Column(db.DateTime,    default=datetime.utcnow)
    user_id     = db.Column(db.Integer,     db.ForeignKey('users.id'), nullable=False)


# ============================================================
# AUTH HELPERS
# ============================================================

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to continue.', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated

def current_user():
    if 'user_id' in session:
        u = User.query.get(session['user_id'])
        if u is None:
            session.clear()
        return u
    return None

# Inject current_user into every template automatically
@app.context_processor
def inject_user():
    return dict(current_user=current_user())


# ============================================================
# PUBLIC ROUTES
# ============================================================

@app.route('/')
def home():
    featured  = Recipe.query.filter_by(is_public=True).order_by(Recipe.created_at.desc()).limit(6).all()
    total_r   = Recipe.query.filter_by(is_public=True).count()
    total_u   = User.query.count()
    return render_template('home.html', featured_recipes=featured,
                           total_recipes=total_r, total_users=total_u)


@app.route('/explore')
def explore():
    cat    = request.args.get('category', '')
    diff   = request.args.get('difficulty', '')
    q      = request.args.get('q', '')
    sort   = request.args.get('sort', 'newest')

    query = Recipe.query.filter_by(is_public=True)
    if cat:  query = query.filter_by(category=cat)
    if diff: query = query.filter_by(difficulty=diff)
    if q:    query = query.filter(Recipe.title.ilike(f'%{q}%'))

    if sort == 'oldest':     query = query.order_by(Recipe.created_at.asc())
    elif sort == 'quickest': query = query.order_by((Recipe.prep_time + Recipe.cook_time).asc())
    else:                    query = query.order_by(Recipe.created_at.desc())

    recipes    = query.all()
    categories = [c[0] for c in db.session.query(Recipe.category).distinct().all()]
    return render_template('explore.html', recipes=recipes, categories=categories,
                           cat=cat, diff=diff, q=q, sort=sort)


@app.route('/recipe/<int:rid>')
def view_recipe(rid):
    recipe = Recipe.query.get_or_404(rid)
    cu = current_user()
    if not recipe.is_public and (not cu or cu.id != recipe.user_id):
        flash('This recipe is private.', 'warning')
        return redirect(url_for('home'))
    ingredients = [i.strip() for i in recipe.ingredients.split('\n') if i.strip()]
    # Split instructions into steps
    steps = [s.strip() for s in recipe.instructions.split('\n\n') if s.strip()]
    if not steps:
        steps = [s.strip() for s in recipe.instructions.split('\n') if s.strip()]
    return render_template('view_recipe.html', recipe=recipe,
                           ingredients=ingredients, steps=steps)


@app.route('/chef/<int:uid>')
def public_profile(uid):
    chef       = User.query.get_or_404(uid)
    recipes    = Recipe.query.filter_by(user_id=uid, is_public=True).order_by(Recipe.created_at.desc()).all()
    skills     = Skill.query.filter_by(user_id=uid).all()
    techs      = Technology.query.filter_by(user_id=uid).all()
    return render_template('public_profile.html', chef=chef,
                           recipes=recipes, skills=skills, technologies=techs)


# ============================================================
# AUTH ROUTES
# ============================================================

@app.route('/register', methods=['GET', 'POST'])
def register():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email    = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        confirm  = request.form.get('confirm_password', '')
        errors   = []

        if len(username) < 3:               errors.append('Username must be at least 3 characters.')
        if '@' not in email:                errors.append('Invalid email address.')
        if len(password) < 6:              errors.append('Password must be at least 6 characters.')
        if password != confirm:            errors.append('Passwords do not match.')
        if User.query.filter_by(username=username).first(): errors.append('Username already taken.')
        if User.query.filter_by(email=email).first():       errors.append('Email already registered.')

        if errors:
            for e in errors: flash(e, 'danger')
            return render_template('register.html', username=username, email=email)

        u = User(username=username, email=email)
        u.set_password(password)
        db.session.add(u)
        db.session.commit()
        flash(f'Welcome aboard, {username}! Please log in.', 'success')
        return redirect(url_for('login'))

    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    if request.method == 'POST':
        email    = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        user     = User.query.filter_by(email=email).first()
        if user and user.check_password(password):
            session['user_id']  = user.id
            session['username'] = user.username
            flash(f'Welcome back, {user.username}!', 'success')
            return redirect(url_for('dashboard'))
        flash('Incorrect email or password.', 'danger')
    return render_template('login.html')


@app.route('/logout')
def logout():
    session.clear()
    flash('You\'ve been logged out. Come back soon!', 'info')
    return redirect(url_for('home'))


# ============================================================
# DASHBOARD
# ============================================================

@app.route('/dashboard')
@login_required
def dashboard():
    u = current_user()
    if u is None:
        session.clear()
        flash('Session expired. Please log in again.', 'warning')
        return redirect(url_for('login'))
    recs  = Recipe.query.filter_by(user_id=u.id).order_by(Recipe.created_at.desc()).all()
    skills = Skill.query.filter_by(user_id=u.id).all()
    techs  = Technology.query.filter_by(user_id=u.id).all()
    return render_template('dashboard.html', user=u, recipes=recs,
                           skills=skills, technologies=techs,
                           skill_levels=SKILL_LEVELS, tech_categories=TECH_CATEGORIES)


@app.route('/profile/update', methods=['GET', 'POST'])
@login_required
def update_profile():
    u = current_user()
    if request.method == 'POST':
        username     = request.form.get('username', '').strip()
        email        = request.form.get('email', '').strip().lower()
        bio          = request.form.get('bio', '').strip()
        new_password = request.form.get('new_password', '')
        confirm      = request.form.get('confirm_password', '')
        errors       = []

        if username != u.username and User.query.filter_by(username=username).first():
            errors.append('Username already taken.')
        if email != u.email and User.query.filter_by(email=email).first():
            errors.append('Email already in use.')
        if new_password and len(new_password) < 6:
            errors.append('New password must be at least 6 characters.')
        if new_password and new_password != confirm:
            errors.append('Passwords do not match.')

        if errors:
            for e in errors: flash(e, 'danger')
            return render_template('update_profile.html', user=u)

        u.username = username
        u.email    = email
        u.bio      = bio
        if new_password: u.set_password(new_password)
        db.session.commit()
        session['username'] = username
        flash('Profile updated successfully!', 'success')
        return redirect(url_for('dashboard'))

    return render_template('update_profile.html', user=u)


# ============================================================
# RECIPE CRUD
# ============================================================

@app.route('/recipe/add', methods=['GET', 'POST'])
@login_required
def add_recipe():
    u = current_user()
    if request.method == 'POST':
        title        = request.form.get('title', '').strip()
        description  = request.form.get('description', '').strip()
        ingredients  = request.form.get('ingredients', '').strip()
        instructions = request.form.get('instructions', '').strip()
        errors = []
        if not title:        errors.append('Title is required.')
        if not description:  errors.append('Description is required.')
        if not ingredients:  errors.append('Ingredients are required.')
        if not instructions: errors.append('Instructions are required.')

        if errors:
            for e in errors: flash(e, 'danger')
            return render_template('add_recipe.html', user=u,
                                   categories=RECIPE_CATEGORIES, difficulties=DIFFICULTY_LEVELS)

        r = Recipe(
            title=title, description=description,
            ingredients=ingredients, instructions=instructions,
            prep_time=int(request.form.get('prep_time', 0) or 0),
            cook_time=int(request.form.get('cook_time', 0) or 0),
            servings=int(request.form.get('servings', 4) or 4),
            difficulty=request.form.get('difficulty', 'Medium'),
            category=request.form.get('category', 'Other'),
            image_url=request.form.get('image_url', '').strip(),
            is_public=request.form.get('is_public') == 'on',
            user_id=u.id
        )
        db.session.add(r)
        db.session.commit()
        flash(f'"{title}" published!', 'success')
        return redirect(url_for('view_recipe', rid=r.id))

    return render_template('add_recipe.html', user=u,
                           categories=RECIPE_CATEGORIES, difficulties=DIFFICULTY_LEVELS)


@app.route('/recipe/edit/<int:rid>', methods=['GET', 'POST'])
@login_required
def edit_recipe(rid):
    u = current_user()
    r = Recipe.query.get_or_404(rid)
    if r.user_id != u.id:
        flash('Unauthorized.', 'danger')
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        r.title        = request.form.get('title', r.title).strip()
        r.description  = request.form.get('description', r.description).strip()
        r.ingredients  = request.form.get('ingredients', r.ingredients).strip()
        r.instructions = request.form.get('instructions', r.instructions).strip()
        r.prep_time    = int(request.form.get('prep_time', r.prep_time) or 0)
        r.cook_time    = int(request.form.get('cook_time', r.cook_time) or 0)
        r.servings     = int(request.form.get('servings', r.servings) or 4)
        r.difficulty   = request.form.get('difficulty', r.difficulty)
        r.category     = request.form.get('category', r.category)
        r.image_url    = request.form.get('image_url', r.image_url).strip()
        r.is_public    = request.form.get('is_public') == 'on'
        r.updated_at   = datetime.utcnow()
        db.session.commit()
        flash('Recipe updated!', 'success')
        return redirect(url_for('view_recipe', rid=r.id))

    return render_template('edit_recipe.html', recipe=r, user=u,
                           categories=RECIPE_CATEGORIES, difficulties=DIFFICULTY_LEVELS)


@app.route('/recipe/delete/<int:rid>', methods=['POST'])
@login_required
def delete_recipe(rid):
    u = current_user()
    r = Recipe.query.get_or_404(rid)
    if r.user_id != u.id:
        flash('Unauthorized.', 'danger')
        return redirect(url_for('dashboard'))
    db.session.delete(r)
    db.session.commit()
    flash('Recipe deleted.', 'info')
    return redirect(url_for('dashboard'))


# ============================================================
# SKILL CRUD
# ============================================================

@app.route('/skill/add', methods=['POST'])
@login_required
def add_skill():
    u = current_user()
    name = request.form.get('skill_name', '').strip()
    if not name:
        flash('Skill name required.', 'danger')
        return redirect(url_for('dashboard'))
    s = Skill(name=name,
              level=request.form.get('skill_level', 'Beginner'),
              description=request.form.get('skill_description', '').strip(),
              user_id=u.id)
    db.session.add(s)
    db.session.commit()
    flash(f'Skill "{name}" added!', 'success')
    return redirect(url_for('dashboard'))

@app.route('/skill/edit/<int:sid>', methods=['POST'])
@login_required
def edit_skill(sid):
    u = current_user()
    s = Skill.query.get_or_404(sid)
    if s.user_id != u.id:
        flash('Unauthorized.', 'danger')
        return redirect(url_for('dashboard'))
    s.name        = request.form.get('skill_name', s.name).strip()
    s.level       = request.form.get('skill_level', s.level)
    s.description = request.form.get('skill_description', s.description).strip()
    db.session.commit()
    flash('Skill updated!', 'success')
    return redirect(url_for('dashboard'))

@app.route('/skill/delete/<int:sid>', methods=['POST'])
@login_required
def delete_skill(sid):
    u = current_user()
    s = Skill.query.get_or_404(sid)
    if s.user_id != u.id:
        flash('Unauthorized.', 'danger')
        return redirect(url_for('dashboard'))
    db.session.delete(s)
    db.session.commit()
    flash('Skill removed.', 'info')
    return redirect(url_for('dashboard'))


# ============================================================
# TECHNOLOGY CRUD
# ============================================================

@app.route('/technology/add', methods=['POST'])
@login_required
def add_technology():
    u = current_user()
    name = request.form.get('tech_name', '').strip()
    if not name:
        flash('Equipment name required.', 'danger')
        return redirect(url_for('dashboard'))
    t = Technology(name=name,
                   category=request.form.get('tech_category', 'Equipment'),
                   description=request.form.get('tech_description', '').strip(),
                   icon=request.form.get('tech_icon', '🍳').strip() or '🍳',
                   user_id=u.id)
    db.session.add(t)
    db.session.commit()
    flash(f'Equipment "{name}" added!', 'success')
    return redirect(url_for('dashboard'))

@app.route('/technology/edit/<int:tid>', methods=['POST'])
@login_required
def edit_technology(tid):
    u = current_user()
    t = Technology.query.get_or_404(tid)
    if t.user_id != u.id:
        flash('Unauthorized.', 'danger')
        return redirect(url_for('dashboard'))
    t.name        = request.form.get('tech_name', t.name).strip()
    t.category    = request.form.get('tech_category', t.category)
    t.description = request.form.get('tech_description', t.description).strip()
    t.icon        = request.form.get('tech_icon', t.icon).strip() or t.icon
    db.session.commit()
    flash('Equipment updated!', 'success')
    return redirect(url_for('dashboard'))

@app.route('/technology/delete/<int:tid>', methods=['POST'])
@login_required
def delete_technology(tid):
    u = current_user()
    t = Technology.query.get_or_404(tid)
    if t.user_id != u.id:
        flash('Unauthorized.', 'danger')
        return redirect(url_for('dashboard'))
    db.session.delete(t)
    db.session.commit()
    flash('Equipment removed.', 'info')
    return redirect(url_for('dashboard'))


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        print("✅  Database ready")
        print("🚀  FlavourShare running at http://localhost:5000")
    app.run(debug=True, port=5000)
