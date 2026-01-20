# tests/test_upload.py
import io
import pytest
import requests
from models.upload import Upload
from models.content import Content
from flask import url_for

def test_text_upload(client, app_context):
    # 创建一个模拟文本文件
    data = {
        'user_id': '123',
        'content_type': 'Text',
        'remark': 'test text file',
        'content_data': (io.BytesIO(b"Hello, this is a test."), 'test.txt')
    }
    response = client.post("/upload", data=data, content_type='multipart/form-data')
    assert response.status_code == 201
    json_data = response.get_json()
    assert 'upload_id' in json_data
    upload_id = json_data['upload_id']

    # 确认数据库中存在对应记录
    upl = Upload.query.filter_by(upload_id=upload_id).first()
    assert upl is not None
    assert upl.status == "Pending"

    content = Content.query.filter_by(upload_id=upload_id).first()
    assert content is not None
    assert content.content_type == "Text"
    assert content.status == "Pending"

def test_image_upload(client, app_context, monkeypatch):
    # 模拟 imagehub 上传成功的mock
    def mock_imagehub(*args, **kwargs):
        return "https://mocked.image.url/test.jpg"

    from utils.imagehub import upload_image_to_imagehub
    monkeypatch.setattr('utils.imagehub.upload_image_to_imagehub', mock_imagehub)
    img_dir = 'tests/assets/image.png'

    data = {
        'user_id': '456',
        'content_type': 'Image',
        'remark': 'test image file',
        'content_data': (open(img_dir, 'rb'), 'test.png')
    }

    response = client.post("/upload", data=data, content_type='multipart/form-data')
    assert response.status_code == 201
    json_data = response.get_json()

    delete_url = json_data['delete_url']

    assert 'upload_id' in json_data

    upload_id = json_data['upload_id']
    upl = Upload.query.filter_by(upload_id=upload_id).first()
    assert upl is not None
    assert upl.status == "Pending"

    content = Content.query.filter_by(upload_id=upload_id).first()
    assert content is not None
    assert content.content_type == "Image"
    assert "test.png" in str(content.meta_data)

    response = requests.get(delete_url)
    assert response.status_code == 404
