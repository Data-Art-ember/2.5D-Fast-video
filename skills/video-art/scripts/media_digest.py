"""Content identity shared by capture, batch import and delivery checks."""

import hashlib


def digest(path):
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()
