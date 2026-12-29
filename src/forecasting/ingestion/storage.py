"""Append-only Parquet storage for raw API responses, in S3 or MinIO.

A write never replaces an existing key; each run adds a new, uniquely named file.
"""

import io
from datetime import datetime

import boto3
import pyarrow as pa
import pyarrow.parquet as pq

from forecasting.config import get_settings


def _client():
    settings = get_settings()
    return boto3.client(
        "s3",
        endpoint_url=settings.s3_endpoint_url,
        aws_access_key_id=settings.aws_access_key_id.get_secret_value() or None,
        aws_secret_access_key=settings.aws_secret_access_key.get_secret_value() or None,
        region_name=settings.aws_default_region,
    )


def ensure_bucket() -> None:
    """Create the configured bucket if it does not already exist."""
    client = _client()
    settings = get_settings()
    existing = {b["Name"] for b in client.list_buckets()["Buckets"]}
    if settings.s3_bucket in existing:
        return
    if settings.s3_endpoint_url or settings.aws_default_region == "us-east-1":
        client.create_bucket(Bucket=settings.s3_bucket)
    else:
        client.create_bucket(
            Bucket=settings.s3_bucket,
            CreateBucketConfiguration={"LocationConstraint": settings.aws_default_region},
        )


def write_raw(key_prefix: str, table: pa.Table, retrieved_at: datetime) -> str:
    """Write one new Parquet file under `key_prefix`; existing files are untouched."""
    key = f"{key_prefix}/{retrieved_at.strftime('%Y%m%dT%H%M%S%f')}Z.parquet"
    buffer = io.BytesIO()
    pq.write_table(table, buffer)
    _client().put_object(Bucket=get_settings().s3_bucket, Key=key, Body=buffer.getvalue())
    return key


def list_keys(key_prefix: str) -> list[str]:
    """Every key under `key_prefix`, oldest first."""
    client = _client()
    paginator = client.get_paginator("list_objects_v2")
    keys = []
    for page in paginator.paginate(Bucket=get_settings().s3_bucket, Prefix=f"{key_prefix}/"):
        keys.extend(obj["Key"] for obj in page.get("Contents", []))
    return sorted(keys)


def read_raw(key: str) -> pa.Table:
    """Read one Parquet file by its exact key."""
    body = _client().get_object(Bucket=get_settings().s3_bucket, Key=key)["Body"].read()
    return pq.read_table(io.BytesIO(body))
