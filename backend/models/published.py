# models/published.py
from datetime import datetime

from backend.extensions import db


class PublishedMeme(db.Model):
    """A snapshot of a meme posted to the social feed.

    The feed is a reverse queue capped at FEED_SIZE: new publishes append,
    and entries pushed past the cap are deleted outright (row + image file).
    Snapshots own their image copy, so the author's gallery stays untouched.
    """
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    filename = db.Column(db.String(200), nullable=False, unique=True)
    author = db.Column(db.String(30), nullable=False, default='anonymous')
    published_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'author': self.author,
            'published_at': self.published_at.isoformat() + 'Z',
            'image_url': f'/api/social/{self.id}/image',
        }

    def __repr__(self):
        return f'<PublishedMeme {self.title} by {self.author}>'
