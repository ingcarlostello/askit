import asyncio
from typing import TYPE_CHECKING

import boto3
from botocore.config import Config

if TYPE_CHECKING:
    from mypy_boto3_s3 import S3Client


class R2Storage:
    """Cloudflare R2 through its S3-compatible API. The bucket is private: no
    object is ever public (rules, 16)."""

    def __init__(
        self, *, account_id: str, access_key_id: str, secret_access_key: str, bucket: str
    ) -> None:
        # Creating the client does no network I/O.
        self._client: S3Client = boto3.client(
            "s3",
            endpoint_url=f"https://{account_id}.r2.cloudflarestorage.com",
            aws_access_key_id=access_key_id,
            aws_secret_access_key=secret_access_key,
            region_name="auto",
            config=Config(
                signature_version="s3v4",
                connect_timeout=5,
                read_timeout=30,
                retries={"max_attempts": 3, "mode": "standard"},
            ),
        )
        self._bucket = bucket

    async def put(self, key: str, data: bytes, content_type: str) -> None:
        # boto3 blocks: keep it off the event loop (rules, 5).
        await asyncio.to_thread(
            self._client.put_object,
            Bucket=self._bucket,
            Key=key,
            Body=data,
            ContentType=content_type,
        )

    async def get(self, key: str) -> bytes:
        return await asyncio.to_thread(self._read, key)

    async def delete(self, key: str) -> None:
        await asyncio.to_thread(self._client.delete_object, Bucket=self._bucket, Key=key)

    def _read(self, key: str) -> bytes:
        # Reading the body is network I/O too, so it stays in the worker thread.
        return self._client.get_object(Bucket=self._bucket, Key=key)["Body"].read()
