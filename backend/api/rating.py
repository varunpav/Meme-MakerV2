# api/rating.py — the two ranking systems: star ratings and head-to-head ELO
import random

from flask import jsonify, request

from backend.api import api_bp
from backend.api.auth import current_user
from backend.api.meme import _gallery_id
from backend.extensions import db
from backend.models import PublishedMeme, StarRating

ELO_K = 32


def _rater_key():
    """Stable identity for ratings: the account, or the guest session."""
    user = current_user()
    if user is not None:
        return f'user:{user.id}'
    return f'session:{_gallery_id(create=True)}'


def _my_ratings():
    rows = StarRating.query.filter_by(rater=_rater_key()).all()
    return {r.published_meme_id: r.value for r in rows}


@api_bp.route('/rating/memes', methods=['GET'])
def rating_memes():
    mine = _my_ratings()
    avg_elo = PublishedMeme.average_elo()
    entries = (PublishedMeme.query
               .order_by(PublishedMeme.published_at.desc(), PublishedMeme.id.desc())
               .all())
    return jsonify({'memes': [e.to_dict(my_rating=mine.get(e.id), avg_elo=avg_elo)
                              for e in entries]})


@api_bp.route('/rating/stars', methods=['POST'])
def rate_stars():
    data = request.get_json(silent=True) or {}
    meme_id = data.get('meme_id')
    value = data.get('value')

    if (not isinstance(value, (int, float)) or not 0.5 <= value <= 5
            or (value * 2) % 1 != 0):
        return jsonify({'error': 'Rating must be 0.5-5 in half-star steps'}), 400
    entry = db.session.get(PublishedMeme, meme_id) if meme_id else None
    if entry is None:
        return jsonify({'error': 'Not found'}), 404

    rater = _rater_key()
    rating = StarRating.query.filter_by(published_meme_id=entry.id,
                                        rater=rater).first()
    if rating is None:
        rating = StarRating(published_meme_id=entry.id, rater=rater)
        db.session.add(rating)
    rating.value = float(value)
    db.session.commit()

    return jsonify(entry.to_dict(my_rating=rating.value))


@api_bp.route('/rating/matchup', methods=['GET'])
def get_matchup():
    entries = PublishedMeme.query.all()
    if len(entries) < 2:
        return jsonify({'memes': []})
    pair = random.sample(entries, 2)
    mine = _my_ratings()
    avg_elo = PublishedMeme.average_elo()
    return jsonify({'memes': [e.to_dict(my_rating=mine.get(e.id), avg_elo=avg_elo)
                              for e in pair]})


@api_bp.route('/rating/matchup', methods=['POST'])
def vote_matchup():
    data = request.get_json(silent=True) or {}
    winner = db.session.get(PublishedMeme, data.get('winner_id') or 0)
    loser = db.session.get(PublishedMeme, data.get('loser_id') or 0)
    if winner is None or loser is None or winner.id == loser.id:
        return jsonify({'error': 'Pick two different published memes'}), 400

    # standard ELO with K=32
    expected_winner = 1 / (1 + 10 ** ((loser.elo - winner.elo) / 400))
    winner.elo += ELO_K * (1 - expected_winner)
    loser.elo -= ELO_K * (1 - expected_winner)
    db.session.commit()

    avg_elo = PublishedMeme.average_elo()
    return jsonify({'winner': winner.to_dict(avg_elo=avg_elo),
                    'loser': loser.to_dict(avg_elo=avg_elo)})
