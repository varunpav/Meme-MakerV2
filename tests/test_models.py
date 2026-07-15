# tests/test_models.py
from backend.extensions import db
from backend.models import Meme


def test_new_meme(app):
    """
    GIVEN a Meme model
    WHEN a new Meme is created
    THEN check the title, filename, and created_at fields are defined correctly
    """
    meme = Meme(title='Dog eating homework', filename='abc123.png')
    with app.app_context():
        db.session.add(meme)
        db.session.commit()

        saved = db.session.get(Meme, meme.id)
        assert saved.title == 'Dog eating homework'
        assert saved.filename == 'abc123.png'
        assert saved.created_at is not None
        assert saved.to_dict()['image_url'] == f'/api/memes/{saved.id}/image'
