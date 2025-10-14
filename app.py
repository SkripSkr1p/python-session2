from flask import Flask, render_template, request, redirect, url_for, flash, send_from_directory
from flask_migrate import Migrate
from flask_login import (
    LoginManager,
    login_user,
    logout_user,
    login_required,
    current_user
)
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import os

from models import db, Director, Movie, Scene, User, Like

app = Flask(__name__, 
            template_folder='templates', 
            static_folder='static')
app.config['SECRET_KEY'] = 'поменяй_на_свой_SECRET_KEY'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///films.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

db.init_app(app)
migrate = Migrate(app, db)

login_manager = LoginManager(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

def allowed_file(filename):
    """Check if the uploaded file has an allowed extension"""
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp'}
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/uploads/<filename>')
def uploaded_file(filename):
    """Serve uploaded files"""
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)



@app.route('/')
def index():
    return render_template('index.html')


@app.route('/movies')
def movie_list():
    movies = Movie.query.order_by(Movie.year.desc()).all()
    return render_template('movies.html', movies=movies)


@app.route('/movies/<int:movie_id>')
def movie_detail(movie_id):
    movie  = Movie.query.get_or_404(movie_id)
    scenes = Scene.query.filter_by(movie_id=movie_id)\
                        .order_by(Scene.scene_number).all()
    return render_template('movie_detail.html',
                           movie=movie, scenes=scenes)


@app.route('/movies/add', methods=['GET','POST'])
@login_required
def add_movie():
    if request.method == 'POST':
        # Handle file upload
        image_path = None
        if 'image' in request.files:
            file = request.files['image']
            if file and file.filename != '' and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                # Add timestamp to make filename unique
                import time
                timestamp = str(int(time.time()))
                name, ext = os.path.splitext(filename)
                filename = f"{name}_{timestamp}{ext}"
                file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                file.save(file_path)
                image_path = file_path
            elif file and file.filename != '':
                flash('Неподдерживаемый формат файла. Разрешены: PNG, JPG, JPEG, GIF, BMP', 'error')
                return redirect(url_for('add_movie'))
        
        m = Movie(
            title=request.form['title'],
            year=request.form['year'],
            director_id=request.form['director'],
            image_path=image_path
        )
        db.session.add(m)
        db.session.commit()
        flash('Фильм добавлен', 'success')
        return redirect(url_for('movie_list'))
    directors = Director.query.all()
    return render_template('add_movie.html', directors=directors)


@app.route('/movies/<int:movie_id>/add-scene', methods=['GET','POST'])
@login_required
def add_scene(movie_id):
    movie = Movie.query.get_or_404(movie_id)
    if request.method == 'POST':
        s = Scene(
            title=request.form['title'],
            duration=request.form['duration'],
            scene_number=request.form['scene_number'],
            movie_id=movie.id
        )
        db.session.add(s)
        db.session.commit()
        flash('Сцена добавлена', 'success')
        return redirect(url_for('movie_detail', movie_id=movie.id))
    return render_template('add_scene.html', movie=movie)


@app.route('/scenes/<int:scene_id>/like', methods=['POST'])
@login_required
def like_scene(scene_id):
    exists = Like.query.filter_by(
        user_id=current_user.id,
        scene_id=scene_id
    ).first()
    if exists:
        flash('Вы уже лайкали эту сцену', 'warning')
    else:
        db.session.add(Like(user_id=current_user.id,
                            scene_id=scene_id))
        db.session.commit()
        flash('Лайк сохранён', 'success')
    return redirect(request.referrer or url_for('movie_list'))


@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        u = User(
            username=request.form['username'],
            password=generate_password_hash(request.form['password'])
        )
        db.session.add(u)
        db.session.commit()
        flash('Вы зарегистрированы, войдите', 'success')
        return redirect(url_for('login'))
    return render_template('register.html')


@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        u = User.query.filter_by(
            username=request.form['username']
        ).first()
        if u and check_password_hash(u.password,
                                     request.form['password']):
            login_user(u)
            return redirect(url_for('index'))
        flash('Неверные учётные данные', 'danger')
    return render_template('login.html')


@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))


if __name__ == '__main__':
    app.run(debug=True)