class Config:
    SQLALCHEMY_DATABASE_URI = 'sqlite:///meme_maker.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # uploads capped at 16 MB
