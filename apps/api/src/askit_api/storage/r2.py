import asyncio
from typing import TYPE_CHECKING

import boto3
from botocore.config import Config

if TYPE_CHECKING:
    from mypy_boto3_s3 import S3Client
    from mypy_boto3_s3.type_defs import ObjectIdentifierTypeDef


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

    async def delete_prefix(self, prefix: str) -> int:
        if not prefix.endswith("/"):
            # A prefix without its slash would also take a longer id's objects.
            raise ValueError("a prefix ends with /")
        return await asyncio.to_thread(self._delete_prefix, prefix)

    def _delete_prefix(self, prefix: str) -> int:
        deleted = 0
        pages = self._client.get_paginator("list_objects_v2").paginate(
            Bucket=self._bucket, Prefix=prefix
        )
        for page in pages:
            # A page lists at most 1,000 keys, as many as one delete takes.
            keys: list[ObjectIdentifierTypeDef] = [
                {"Key": item["Key"]} for item in page.get("Contents", [])
            ]
            if not keys:
                continue
            result = self._client.delete_objects(
                Bucket=self._bucket, Delete={"Objects": keys, "Quiet": True}
            )
            if result.get("Errors"):
                raise RuntimeError(f"R2 kept {len(result['Errors'])} objects under the prefix")
            deleted += len(keys)
        return deleted

    def _read(self, key: str) -> bytes:
        # Reading the body is network I/O too, so it stays in the worker thread.
        return self._client.get_object(Bucket=self._bucket, Key=key)["Body"].read()
