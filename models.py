from flask_sqlalchemy import SQLAlchemy
from flask_login     import UserMixin

db = SQLAlchemy()

class Director(db.Model):
    tablename = 'director'
    id     = db.Column(db.Integer, primary_key=True)
    name   = db.Column(db.String(100), nullable=False)
    movies = db.relationship('Movie', backref='director', lazy=True)

class Movie(db.Model):
    tablename = 'movie'
    id          = db.Column(db.Integer, primary_key=True)
    title       = db.Column(db.String(100), nullable=False)
    year        = db.Column(db.String(4), nullable=False)
    director_id = db.Column(db.Integer,
                            db.ForeignKey('director.id'),
                            nullable=False)
    image_path  = db.Column(db.String(200), nullable=True)  # Path to PNG image
    scenes      = db.relationship('Scene', backref='movie', lazy=True)

class Scene(db.Model):
    tablename = 'scene'
    id           = db.Column(db.Integer, primary_key=True)
    title        = db.Column(db.String(100), nullable=False)
    duration     = db.Column(db.String(5), nullable=False)
    scene_number = db.Column(db.Integer, nullable=False)
    movie_id     = db.Column(db.Integer,
                             db.ForeignKey('movie.id'),
                             nullable=False)
    likes        = db.relationship('Like', backref='scene', lazy=True)

class User(db.Model, UserMixin):
    tablename = 'user'
    id       = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50),
                         unique=True,
                         nullable=False)
    password = db.Column(db.String(128), nullable=False)
    likes    = db.relationship('Like', backref='user', lazy=True)

class Like(db.Model):
    tablename = 'like'
    id        = db.Column(db.Integer, primary_key=True)
    user_id   = db.Column(db.Integer,
                          db.ForeignKey('user.id'),
                          nullable=False)
    scene_id  = db.Column(db.Integer,
                          db.ForeignKey('scene.id'),
                          nullable=False)
    timestamp = db.Column(db.DateTime, default=db.func.now())