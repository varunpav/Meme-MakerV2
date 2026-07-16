# api/social.py — publishing and the leaderboard
import os
import shutil
import uuid
from datetime import datetime

from flask import current_app, jsonify, send_from_directory

from backend.api import api_bp
from backend.api.auth import current_user
from backend.api.meme import memes_dir, _owned_meme_or_none
from backend.extensions import db
from backend.models import PublishedMeme, StarRating

# the pool is a reverse queue: publishes append at the tail, and anything
# older than the newest FEED_SIZE entries is popped from the head and
# deleted for good (row + image copy + its ratings)
FEED_SIZE = 10


def published_dir():
    path = os.path.join(current_app.instance_path, 'published')
    os.makedirs(path, exist_ok=True)
    return path


def _trim_feed():
    popped = (PublishedMeme.query
              .order_by(PublishedMeme.published_at.desc(), PublishedMeme.id.desc())
              .offset(FEED_SIZE)
              .all())
    for entry in popped:
        try:
            os.remove(os.path.join(published_dir(), entry.filename))
        except OSError:
            pass
        StarRating.query.filter_by(published_meme_id=entry.id).delete()
        db.session.delete(entry)


@api_bp.route('/memes/<int:meme_id>/publish', methods=['POST'])
def publish_meme(meme_id):
    meme = _owned_meme_or_none(meme_id)
    if meme is None:
        return jsonify({'error': 'Not found'}), 404
    if meme.published_at is not None:
        return jsonify({'error': 'This meme has already been published'}), 409

    source = os.path.join(memes_dir(), meme.filename)
    if not os.path.exists(source):
        return jsonify({'error': 'Meme image is missing'}), 404

    # snapshot the image so the leaderboard entry outlives the gallery copy
    filename = f'{uuid.uuid4().hex}.png'
    shutil.copyfile(source, os.path.join(published_dir(), filename))

    user = current_user()
    entry = PublishedMeme(title=meme.title, filename=filename,
                          author=user.username if user else 'anonymous')
    meme.published_at = datetime.utcnow()
    db.session.add(entry)
    db.session.flush()  # assign the entry's id/ordering before trimming
    _trim_feed()
    db.session.commit()

    return jsonify(entry.to_dict()), 201


@api_bp.route('/leaderboard', methods=['GET'])
def leaderboard():
    entries = PublishedMeme.query.all()  # pool is already capped at FEED_SIZE
    avg_elo = PublishedMeme.average_elo()
    entries = sorted(entries,
                     key=lambda e: (e.score(avg_elo=avg_elo), e.published_at, e.id),
                     reverse=True)[:FEED_SIZE]
    return jsonify({'memes': [e.to_dict(avg_elo=avg_elo) for e in entries]})


@api_bp.route('/published/<int:entry_id>/image', methods=['GET'])
def published_image(entry_id):
    entry = db.session.get(PublishedMeme, entry_id)
    if entry is None:
        return jsonify({'error': 'Not found'}), 404
    return send_from_directory(published_dir(), entry.filename,
                               mimetype='image/png')
