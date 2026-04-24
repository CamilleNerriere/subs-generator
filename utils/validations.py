import os
from urllib.parse import urlparse


BUCKET_DOMAIN = os.getenv('BUCKET_DOMAIN')

def is_valid_presigned_s3_url(url: str) -> bool:
    parsed = urlparse(url)
    return parsed.scheme == "https" and parsed.netloc == BUCKET_DOMAIN