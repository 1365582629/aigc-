# utils/imagehub.py
import requests
from config import IMAGE_HUB_TOKEN

def upload_image_to_imagehub(image_file, filename):
    api_url = "https://www.imagehub.cc/api/1/upload"
    headers = {"X-API-Key": IMAGE_HUB_TOKEN}
    image_file.stream.seek(0)
    files = {"source": image_file.stream, "title": filename}
    response = requests.post(api_url, headers=headers, files=files)
    response.raise_for_status()
    response_data = response.json()
    # print(f"response_data: {response_data}")
    image_url = response_data.get("image", {}).get("url")
    delete_url = response_data.get("image", {}).get("delete_url")
    if not image_url:
        raise Exception("Image upload failed: No URL returned")
    return image_url, delete_url