from decouple import config

SUPABASE_PROJECT_DOMAIN = str(config("AWS_PROJECT_URL", cast=str)).replace(
    "https://", ""
)
SUPABASE_BUCKET = config("AWS_STORAGE_BUCKET_NAME", "media")

STORAGES = {
    "default": {
        "BACKEND": "storages.backends.s3.S3Storage",
        "OPTIONS": {
            "access_key": config("AWS_ACCESS_KEY_ID"),
            "secret_key": config("AWS_SECRET_ACCESS_KEY"),
            "bucket_name": SUPABASE_BUCKET,
            "endpoint_url": config("AWS_S3_ENDPOINT_URL"),
            "region_name": config("AWS_S3_REGION_NAME"),
            "file_overwrite": False,
            "custom_domain": f"{SUPABASE_PROJECT_DOMAIN}/storage/v1/object/public/{SUPABASE_BUCKET}",
            "querystring_auth": False,
        },
    },
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage",
    },
}
