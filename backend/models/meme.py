# models/meme.py
from backend.extensions import db
from datetime import datetime


class Meme(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False, default='Untitled meme')
    filename = db.Column(db.String(200), nullable=False, unique=True)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    # a meme is owned EITHER by an anonymous browser session (ephemeral, swept
    # after 24h) or by an account (permanent) once the session claims one
    session_id = db.Column(db.String(32), nullable=True, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True,
                        index=True)
    # set when posted to the social feed; a meme can be published only once
    published_at = db.Column(db.DateTime, nullable=True)

    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'created_at': self.created_at.isoformat() + 'Z',
            'image_url': f'/api/memes/{self.id}/image',
            'published': self.published_at is not None,
        }

    def __repr__(self):
        return f'<Meme {self.title}>'
