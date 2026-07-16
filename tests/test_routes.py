# tests/test_routes.py
import io

from PIL import Image


def make_test_image():
    buf = io.BytesIO()
    Image.new('RGB', (64, 48), color=(200, 40, 40)).save(buf, format='JPEG')
    buf.seek(0)
    return buf


def save_meme(client, title='Test meme'):
    return client.post('/api/memes', data={
        'image': (make_test_image(), 'meme.jpg'),
        'title': title,
    }, content_type='multipart/form-data')


def register(client, username='tester', password='password123'):
    return client.post('/api/auth/register',
                       json={'username': username, 'password': password})


def login(client, username='tester', password='password123'):
    return client.post('/api/auth/login',
                       json={'username': username, 'password': password})


def test_index_route(client):
    """
    GIVEN a Flask application
    WHEN the '/' page is requested (GET)
    THEN check the response is valid
    """
    response = client.get('/')
    assert response.status_code == 200
    assert b'Meme Maker' in response.data


def test_fresh_session_has_empty_gallery(client):
    """
    GIVEN a visitor with no session cookie
    WHEN the gallery is listed
    THEN it is empty, and unknown meme ids are 404
    """
    response = client.get('/api/memes')
    assert response.status_code == 200
    assert response.get_json()['memes'] == []
    assert client.get('/api/memes/1/image').status_code == 404
    assert client.delete('/api/memes/1').status_code == 404


def test_create_list_fetch_delete_meme(client):
    """
    GIVEN a browser session
    WHEN a meme image is uploaded, listed, fetched, and deleted
    THEN each API call succeeds and the data round-trips
    """
    response = save_meme(client)
    assert response.status_code == 201
    meme = response.get_json()
    assert meme['title'] == 'Test meme'

    response = client.get('/api/memes')
    assert response.status_code == 200
    memes = response.get_json()['memes']
    assert len(memes) == 1
    assert memes[0]['id'] == meme['id']

    response = client.get(meme['image_url'])
    assert response.status_code == 200
    assert response.data[:8] == b'\x89PNG\r\n\x1a\n'
    response.close()  # release the file handle so delete works on Windows

    response = client.delete(f"/api/memes/{meme['id']}")
    assert response.status_code == 204
    assert client.get('/api/memes').get_json()['memes'] == []
    assert client.get(meme['image_url']).status_code == 404


def test_sessions_cannot_access_each_others_memes(app, client):
    """
    GIVEN two browser sessions, one with a saved meme
    WHEN the other session tries to list, fetch, or delete it
    THEN the meme is invisible to them (404 / empty list)
    """
    meme = save_meme(client, title='Private meme').get_json()

    other = app.test_client()
    assert other.get('/api/memes').get_json()['memes'] == []
    assert other.get(meme['image_url']).status_code == 404
    assert other.delete(f"/api/memes/{meme['id']}").status_code == 404

    # even if the other session saves its own meme, it only sees its own
    save_meme(other, title='Other meme')
    other_memes = other.get('/api/memes').get_json()['memes']
    assert [m['title'] for m in other_memes] == ['Other meme']

    # and the original session still has exactly its own meme
    assert len(client.get('/api/memes').get_json()['memes']) == 1


def test_publish_and_social_feed(app, client):
    """
    GIVEN a saved meme
    WHEN it is published
    THEN it appears on the public feed exactly once, attributed correctly
    """
    register(client, 'poster')
    meme = save_meme(client, title='Hot take').get_json()
    assert meme['published'] is False

    response = client.post(f"/api/memes/{meme['id']}/publish")
    assert response.status_code == 201
    entry = response.get_json()
    assert entry['author'] == 'poster'

    # publish-once: second attempt is rejected
    assert client.post(f"/api/memes/{meme['id']}/publish").status_code == 409
    memes = client.get('/api/memes').get_json()['memes']
    assert memes[0]['published'] is True

    # the feed is public: a fresh visitor sees the entry and its image
    visitor = app.test_client()
    feed = visitor.get('/api/leaderboard').get_json()['memes']
    assert [e['title'] for e in feed] == ['Hot take']
    img = visitor.get(feed[0]['image_url'])
    assert img.status_code == 200
    assert img.data[:8] == b'\x89PNG\r\n\x1a\n'
    img.close()

    # the snapshot outlives the gallery copy
    client.delete(f"/api/memes/{meme['id']}")
    assert visitor.get(feed[0]['image_url']).status_code == 200

    # guests publish as 'anonymous'
    guest = app.test_client()
    guest_meme = save_meme(guest, title='Guest meme').get_json()
    entry = guest.post(f"/api/memes/{guest_meme['id']}/publish").get_json()
    assert entry['author'] == 'anonymous'

    # only the owner can publish a meme
    assert visitor.post(f"/api/memes/{guest_meme['id']}/publish").status_code == 404


def test_feed_is_a_capped_queue(app, client):
    """
    GIVEN a feed capped at 10
    WHEN an 11th meme is published
    THEN the oldest entry is popped and deleted from the database and disk
    """
    import os

    from backend.api.social import FEED_SIZE, published_dir
    from backend.extensions import db
    from backend.models import PublishedMeme

    for i in range(FEED_SIZE + 1):
        meme = save_meme(client, title=f'meme {i}').get_json()
        assert client.post(f"/api/memes/{meme['id']}/publish").status_code == 201

    feed = client.get('/api/leaderboard').get_json()['memes']
    titles = [e['title'] for e in feed]
    assert len(feed) == FEED_SIZE
    assert titles[0] == f'meme {FEED_SIZE}'   # newest first
    assert 'meme 0' not in titles             # head popped

    with app.app_context():
        assert PublishedMeme.query.count() == FEED_SIZE  # row really deleted
        files = os.listdir(published_dir())
        assert len(files) == FEED_SIZE                   # file really deleted


def test_create_meme_rejects_invalid_data(client):
    """
    GIVEN a Flask application
    WHEN a meme is created without an image or with a non-image file
    THEN the API responds with 400
    """
    response = client.post('/api/memes', data={'title': 'No image'},
                           content_type='multipart/form-data')
    assert response.status_code == 400

    response = client.post('/api/memes', data={
        'image': (io.BytesIO(b'definitely not an image'), 'fake.png'),
    }, content_type='multipart/form-data')
    assert response.status_code == 400


def test_register_claims_anonymous_gallery(client):
    """
    GIVEN an anonymous session with saved memes
    WHEN the visitor creates an account
    THEN those memes become the account's permanent gallery
    """
    save_meme(client, title='Made before signing up')

    response = register(client, 'varun')
    assert response.status_code == 201
    assert client.get('/api/auth/me').get_json()['user']['username'] == 'varun'

    titles = [m['title'] for m in client.get('/api/memes').get_json()['memes']]
    assert titles == ['Made before signing up']

    # logging out returns an empty anonymous gallery...
    assert client.post('/api/auth/logout').status_code == 204
    assert client.get('/api/auth/me').get_json()['user'] is None
    assert client.get('/api/memes').get_json()['memes'] == []

    # ...and logging back in restores the kept memes
    assert login(client, 'varun').status_code == 200
    titles = [m['title'] for m in client.get('/api/memes').get_json()['memes']]
    assert titles == ['Made before signing up']


def test_login_claims_new_anonymous_memes(client):
    """
    GIVEN an existing account and a fresh anonymous session with a meme
    WHEN the visitor logs in
    THEN the anonymous meme joins the account's existing gallery
    """
    register(client, 'varun')
    save_meme(client, title='Account meme')
    client.post('/api/auth/logout')

    save_meme(client, title='Anonymous meme')
    assert login(client, 'varun').status_code == 200

    titles = {m['title'] for m in client.get('/api/memes').get_json()['memes']}
    assert titles == {'Account meme', 'Anonymous meme'}


def test_auth_validation_and_isolation(app, client):
    """
    GIVEN registration/login rules and two accounts
    WHEN invalid input is sent or one account probes the other's memes
    THEN validation fails cleanly and galleries stay isolated
    """
    assert register(client, 'ab').status_code == 400            # username too short
    assert register(client, 'bad name!').status_code == 400     # bad characters
    assert register(client, 'valid_name', 'short').status_code == 400
    assert register(client, 'alice').status_code == 201
    assert register(app.test_client(), 'ALICE').status_code == 409  # case-insensitive

    meme = save_meme(client, title='Alice meme').get_json()
    assert login(client, 'alice', 'wrongwrong99').status_code == 401

    bob = app.test_client()
    assert register(bob, 'bob').status_code == 201
    assert bob.get('/api/memes').get_json()['memes'] == []
    assert bob.get(meme['image_url']).status_code == 404
    assert bob.delete(f"/api/memes/{meme['id']}").status_code == 404


def test_sweep_spares_account_memes(app, client):
    """
    GIVEN an old account meme and an old anonymous meme
    WHEN the sweep runs
    THEN only the anonymous one is removed
    """
    import datetime

    from backend.extensions import db
    from backend.models import Meme

    register(client, 'keeper')
    kept = save_meme(client, title='Kept forever').get_json()
    client.post('/api/auth/logout')
    anon = save_meme(client, title='Ephemeral').get_json()

    with app.app_context():
        old = datetime.datetime.utcnow() - datetime.timedelta(days=2)
        db.session.get(Meme, kept['id']).created_at = old
        db.session.get(Meme, anon['id']).created_at = old
        db.session.commit()

    save_meme(client, title='Trigger sweep')
    with app.app_context():
        # compare by title: SQLite may reuse the swept row's id for the new meme
        titles = {m.title for m in Meme.query.all()}
        assert 'Kept forever' in titles
        assert 'Ephemeral' not in titles


def test_expired_memes_are_swept(app, client):
    """
    GIVEN a meme older than the retention window
    WHEN a new meme is saved
    THEN the expired one is removed from the database
    """
    import datetime

    from backend.extensions import db
    from backend.models import Meme

    old = save_meme(client, title='Old meme').get_json()
    with app.app_context():
        stale = db.session.get(Meme, old['id'])
        stale.created_at = datetime.datetime.utcnow() - datetime.timedelta(days=2)
        db.session.commit()

    save_meme(client, title='Fresh meme')
    titles = [m['title'] for m in client.get('/api/memes').get_json()['memes']]
    assert titles == ['Fresh meme']
