# tests/test_processing.py
import pytest
from unittest.mock import patch, MagicMock
from models.upload import Upload
from models.content import Content
from models.database import db
from services.processing import process_upload

def test_process_upload_text(app_context):
    # 创建一个等待处理的上传记录和文本内容
    upload = Upload(user_id=1, status="Pending", md5="text_md5")
    db.session.add(upload)
    db.session.commit()

    content = Content(upload_id=upload.upload_id, content_type="Text", data="tests/test.txt", status="Pending")
    db.session.add(content)
    db.session.commit()

    # 创建一个测试文件
    with open("tests/test.txt", "w", encoding="utf-8") as f:
        f.write("This is a test text.")

    with patch('services.processing.classify_text') as mock_classify:
        mock_classify.return_value = ("Human", 90.0)
        process_upload(upload)

    db.session.refresh(upload)
    db.session.refresh(content)
    assert upload.status == "Completed"
    assert content.status == "Completed"

def test_process_upload_image(app_context):
    # 创建一个等待处理的上传记录和图片内容
    upload = Upload(user_id=2, status="Pending", md5="img_md5")
    db.session.add(upload)
    db.session.commit()

    content = Content(upload_id=upload.upload_id, content_type="Image", data="https://mocked.url/image.jpg", status="Pending")
    db.session.add(content)
    db.session.commit()

    with patch('services.processing.detect_image_aigc') as mock_detect:
        mock_detect.return_value = ("aigc", 95.0)
        process_upload(upload)

    db.session.refresh(upload)
    db.session.refresh(content)
    assert upload.status == "Completed"
    assert content.status == "Completed"