# models/published.py
from datetime import datetime

from sqlalchemy import func

from backend.extensions import db

BASE_ELO = 1400.0


class PublishedMeme(db.Model):
    """A snapshot of a meme posted to the leaderboard.

    The pool is a reverse queue capped at FEED_SIZE: new publishes append,
    and entries pushed past the cap are deleted outright (row + image file
    + ratings). Snapshots own their image copy, so the author's gallery
    stays untouched.

    Ranking combines two systems, each normalized to a percentage so they're
    comparable on the same scale:
    - star ratings: star average / 5 (unrated defaults to the midpoint, 2.5)
    - ELO: this entry's ELO / the pool's average ELO, so "exactly as strong
      as the average published meme" reads as 100%, not a fixed baseline
    The final score is the average of the two percentages.
    """
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    filename = db.Column(db.String(200), nullable=False, unique=True)
    author = db.Column(db.String(30), nullable=False, default='anonymous')
    published_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    elo = db.Column(db.Float, nullable=False, default=BASE_ELO)

    def star_stats(self):
        avg, count = (db.session
                      .query(func.avg(StarRating.value), func.count(StarRating.id))
                      .filter(StarRating.published_meme_id == self.id)
                      .one())
        return (round(avg, 2) if avg is not None else None), count

    @staticmethod
    def average_elo():
        """The pool's mean ELO — the denominator that makes ELO relative."""
        avg = db.session.query(func.avg(PublishedMeme.elo)).scalar()
        return avg if avg else BASE_ELO

    def score(self, avg_elo=None):
        if avg_elo is None:
            avg_elo = PublishedMeme.average_elo()
        stars, _ = self.star_stats()
        star_pct = (stars if stars is not None else 2.5) / 5
        elo_pct = self.elo / avg_elo if avg_elo else 1.0
        return round((star_pct + elo_pct) / 2 * 100, 1)

    def to_dict(self, my_rating=None, avg_elo=None):
        stars, count = self.star_stats()
        return {
            'id': self.id,
            'title': self.title,
            'author': self.author,
            'published_at': self.published_at.isoformat() + 'Z',
            'image_url': f'/api/published/{self.id}/image',
            'elo': round(self.elo),
            'stars': stars,
            'rating_count': count,
            'score': self.score(avg_elo=avg_elo),
            'my_rating': my_rating,
        }

    def __repr__(self):
        return f'<PublishedMeme {self.title} by {self.author}>'


class StarRating(db.Model):
    """One user's (or guest session's) star rating of a published meme."""
    id = db.Column(db.Integer, primary_key=True)
    published_meme_id = db.Column(db.Integer,
                                  db.ForeignKey('published_meme.id'),
                                  nullable=False, index=True)
    rater = db.Column(db.String(64), nullable=False)  # 'user:<id>' or 'session:<gallery id>'
    value = db.Column(db.Float, nullable=False)  # 0.5-5.0 in half-star steps

    __table_args__ = (
        db.UniqueConstraint('published_meme_id', 'rater',
                            name='uq_rating_meme_rater'),
    )
