"""Reconcile the public architecture catalog with the current S3 objects."""
import hashlib
import io
import json
import logging
import os
import re
import warnings
from pathlib import PurePosixPath

import boto3
from botocore.exceptions import ClientError
from PIL import Image, ImageOps, UnidentifiedImageError

BUCKET = os.environ["BUCKET"]
ROOT = "use_cases/brar/"
INPUT = ROOT + "images/architectures/"
OUTPUT = ROOT + "images/architecture-gallery/"
CATALOG = OUTPUT + "architectures.json"
GROUPS = {"mlops": "MLOps", "generative-ai": "Generative AI", "genai": "Generative AI",
          "devops": "DevOps", "networking": "Networking", "security": "Security",
          "data": "Data Engineering", "cloud": "Cloud Architecture"}
CASES = {"brar", "skin-cancer", "kit-digital", "hackathon", "checkmk",
         "aws-config-banking", "packer-red-hat-ami", "sap-sales-forecast", "serverless-landing-zone", "hybrid-data-lake", "pharma-forecasting"}
Image.MAX_IMAGE_PIXELS = 40000000
warnings.simplefilter("error", Image.DecompressionBombWarning)
s3 = boto3.client("s3")


def objects(prefix):
    for page in s3.get_paginator("list_objects_v2").paginate(Bucket=BUCKET, Prefix=prefix):
        yield from page.get("Contents", [])


def entry(obj, existing):
    key = obj["Key"]
    path = PurePosixPath(key[len(INPUT):])
    if path.suffix.lower() not in {".png", ".jpg", ".jpeg", ".webp"} or obj["Size"] > 30*1024**2:
        return
    token = hashlib.sha256((key + obj["ETag"]).encode()).hexdigest()[:32]
    thumb = OUTPUT + token + ".webp"
    full = OUTPUT + token + "-full.webp"
    missing = thumb not in existing or full not in existing
    read = s3.get_object if missing else s3.head_object
    source = read(Bucket=BUCKET, Key=key, IfMatch=obj["ETag"])
    meta = source["Metadata"]
    try:
        if missing:
            with Image.open(io.BytesIO(source["Body"].read()), formats=["PNG", "JPEG", "WEBP"]) as im:
                im = ImageOps.exif_transpose(im)
                im.thumbnail((8000, 8000), Image.Resampling.LANCZOS)
                im = im.convert("RGBA")
                canvas = Image.new("RGB", im.size, "white")
                canvas.paste(im, mask=im.getchannel("A"))
                for target, width in [(full, 8000), (thumb, 900)]:
                    canvas.thumbnail((width, width), Image.Resampling.LANCZOS)
                    buf = io.BytesIO()
                    canvas.save(buf, "WEBP", quality=94, method=3)
                    s3.put_object(Bucket=BUCKET, Key=target, Body=buf.getvalue(),
                                  ContentType="image/webp", CacheControl="public,max-age=86400")
    except (UnidentifiedImageError, Image.DecompressionBombError, Image.DecompressionBombWarning,
            OSError, ValueError) as error:
        logging.warning("Invalid image %s: %s", key, error)
        return
    finally:
        if missing:
            source["Body"].close()
    folders = [p.lower() for p in path.parts[:-1]]
    category = next((GROUPS[p] for p in folders if p in GROUPS), "Other")
    case = next((p for p in folders if p in CASES), "")
    title = re.sub(r"[-_]+", " ", path.stem).strip()
    return dict(title=meta.get("title") or title[:1].upper()+title[1:], category=category,
                description=meta.get("description", ""), case=case,
                image=full[len(ROOT):], thumbnail=thumb[len(ROOT):])


def handler(event, context):
    # Compare-and-swap prevents a delayed notification overwriting a newer listing.
    for _ in range(5):
        existing = {o["Key"]: o["ETag"] for o in objects(OUTPUT)}
        rows = [row for obj in objects(INPUT) if (row := entry(obj, existing))]
        rows.sort(key=lambda row: (row["category"], row["title"]))
        condition = {"IfMatch": existing[CATALOG]} if CATALOG in existing else {"IfNoneMatch": "*"}
        try:
            s3.put_object(Bucket=BUCKET, Key=CATALOG, ContentType="application/json",
                          CacheControl="no-cache,max-age=0,must-revalidate",
                          Body=json.dumps(rows, ensure_ascii=False).encode(), **condition)
        except ClientError as error:
            if error.response["ResponseMetadata"]["HTTPStatusCode"] in (409, 412):
                continue
            raise
        return {"count": len(rows)}
    raise RuntimeError("Concurrent updates: retry catalog generation")
