# utils/hashing.py
import hashlib

def compute_md5(file_bytes):
    return hashlib.md5(file_bytes).hexdigest()