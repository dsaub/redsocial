from __future__ import annotations

import boto3
import sys
from typing import TYPE_CHECKING

# boto3-stubs es una dependencia de desarrollo: solo se importa para el tipado
if TYPE_CHECKING:
    from mypy_boto3_s3 import S3Client

from botocore.config import Config
from . import settings

if settings.ENDPOINT_URL is None or settings.AWS_ACCESS_KEY_ID is None or settings.AWS_SECRET_ACCESS_KEY is None or settings.BUCKET_NAME is None:
    sys.exit(1)

r2_client: S3Client = boto3.client(
    service_name = "s3",
    endpoint_url = settings.ENDPOINT_URL,
    aws_access_key_id = settings.AWS_ACCESS_KEY_ID,
    aws_secret_access_key = settings.AWS_SECRET_ACCESS_KEY,
    config = Config(signature_version="s3v4")
)
