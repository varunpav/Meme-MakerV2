# models/meme.py
from backend.extensions import db
from datetime import datetime


class Meme(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False, default='Untitled meme')
    filename = db.Column(db.String(200), nullable=False, unique=True)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'created_at': self.created_at.isoformat() + 'Z',
            'image_url': f'/api/memes/{self.id}/image',
        }

    def __repr__(self):
        return f'<Meme {self.title}>'
