from app import app, db
from models import Director, Movie, Scene, User, Like

if __name__ == '__main__':
    with app.app_context():
        db.create_all()

        d1 = Director(name="Christopher Nolan")
        d2 = Director(name="Quentin Tarantino")
        d3 = Director(name="Guy Ritchie")
        db.session.add_all([d1, d2, d3])
        db.session.commit()

        m1 = Movie(title="Inception", year="2010", director=d1)
        m2 = Movie(title="Pulp Fiction", year="1994", director=d2)
        m3 = Movie(title="Lock, Stock and Two Smoking Barrels", year ="1998", director=d3)
        db.session.add_all([m1, m2, m3])
        db.session.commit()

        scenes = [
            Scene(title="Dream within a Dream", duration="5:00", scene_number=1, movie=m1),
            Scene(title="Paris Folding",        duration="2:45", scene_number=2, movie=m1),
            Scene(title="Docking Scene",        duration="6:00", scene_number=3, movie=m2),
            Scene(title="Opening scene",        duration="0:30", scene_number=4, movie=m3),
        ]
        db.session.add_all(scenes)
        db.session.commit()

        print("База данных создана и заполнена.")