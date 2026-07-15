# tests/test_models.py
from backend.extensions import db
from backend.models import Meme, User


def test_new_user(app):
    """
    GIVEN a User model
    WHEN a new User is created
    THEN check the username and hashed password are stored correctly
    """
    user = User(username='john_doe')
    user.set_password('FlaskIsAwesome')
    with app.app_context():
        db.session.add(user)
        db.session.commit()

        saved = db.session.get(User, user.id)
        assert saved.username == 'john_doe'
        assert saved.password_hash != 'FlaskIsAwesome'
        assert saved.check_password('FlaskIsAwesome')
        assert not saved.check_password('NotThePassword')


def test_new_meme(app):
    """
    GIVEN a Meme model
    WHEN a new Meme is created for a browser session
    THEN check the title, filename, session_id, and created_at fields are correct
    """
    meme = Meme(title='Dog eating homework', filename='abc123.png',
                session_id='a' * 32)
    with app.app_context():
        db.session.add(meme)
        db.session.commit()

        saved = db.session.get(Meme, meme.id)
        assert saved.title == 'Dog eating homework'
        assert saved.filename == 'abc123.png'
        assert saved.session_id == 'a' * 32
        assert saved.created_at is not None
        assert saved.to_dict()['image_url'] == f'/api/memes/{saved.id}/image'
