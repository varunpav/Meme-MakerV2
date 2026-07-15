# tests/test_routes.py
import io

from PIL import Image


def make_test_image():
    buf = io.BytesIO()
    Image.new('RGB', (64, 48), color=(200, 40, 40)).save(buf, format='JPEG')
    buf.seek(0)
    return buf


def test_index_route(client):
    """
    GIVEN a Flask application
    WHEN the '/' page is requested (GET)
    THEN check the response is valid
    """
    response = client.get('/')
    assert response.status_code == 200
    assert b'Meme Maker' in response.data


def test_create_list_fetch_delete_meme(client):
    """
    GIVEN a Flask application
    WHEN a meme image is uploaded, listed, fetched, and deleted
    THEN each API call succeeds and the data round-trips
    """
    # create
    response = client.post('/api/memes', data={
        'image': (make_test_image(), 'meme.jpg'),
        'title': 'Test meme',
    }, content_type='multipart/form-data')
    assert response.status_code == 201
    meme = response.get_json()
    assert meme['title'] == 'Test meme'

    # list
    response = client.get('/api/memes')
    assert response.status_code == 200
    memes = response.get_json()['memes']
    assert len(memes) == 1
    assert memes[0]['id'] == meme['id']

    # fetch image (stored normalized to PNG)
    response = client.get(meme['image_url'])
    assert response.status_code == 200
    assert response.data[:8] == b'\x89PNG\r\n\x1a\n'
    response.close()  # release the file handle so delete works on Windows

    # delete
    response = client.delete(f"/api/memes/{meme['id']}")
    assert response.status_code == 204
    assert client.get('/api/memes').get_json()['memes'] == []
    assert client.get(meme['image_url']).status_code == 404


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
