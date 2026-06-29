import os

try:
    import dotenv
    dotenv.load_dotenv()
except ImportError:
    pass

DEBUG = os.environ.get("DEBUG", "False").upper() == "TRUE"

DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///database.db")
SECRET_KEY = os.environ.get("SECRET_KEY", "")


UPLOAD_DIR = os.environ.get("UPLOAD_DIR", "/")
ENDPOINT_URL = os.environ.get("ENDPOINT_URL", None)
AWS_ACCESS_KEY_ID = os.environ.get("AWS_ACCESS_KEY_ID", None)
AWS_SECRET_ACCESS_KEY = os.environ.get("AWS_SECRET_ACCESS_KEY", None)
CUSTOM_MEDIA_URL = os.environ.get("CUSTOM_MEDIA_URL", "")
BUCKET_NAME = os.environ.get("BUCKET_NAME", None)