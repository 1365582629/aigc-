# tests/test_deduplication.py
import pytest
from models.upload import Upload
from models.content import Content
from services.deduplication import handle_deduplication
from models.database import db

def test_handle_deduplication(app_context):
    # 创建一个已完成的上传记录和内容
    upload = Upload(user_id=1, status="Completed", md5="abc123")
    db.session.add(upload)
    db.session.commit()

    content = Content(upload_id=upload.upload_id, content_type="Text", data="some_path", status="Completed")
    db.session.add(content)
    db.session.commit()

    # 测试重复上传处理
    resp = handle_deduplication(user_id=2, md5_hash="abc123", content_type="Text", remark="duplicate test")
    assert resp is not None
    resp_json, status_code = resp
    assert status_code == 200
    assert "Duplicate upload detected" in resp_json["message"]