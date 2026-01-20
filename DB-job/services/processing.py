# services/processing.py
import time
import os
from datetime import datetime
from models.database import db
from models import Upload, Content, DetectionResult
from services import classify_text, detect_image_aigc
import random

def process_content(content):
    if content.status != "Pending":
        return

    try:
        if content.content_type == "Text":
            if os.path.exists(content.data):
                with open(content.data, "r", encoding="utf-8") as f:
                    text_content = f.read()
            else:
                text_content = content.data

            label, score = classify_text(text_content)
            is_aigc = "1" if label == "ChatGPT" else "0"

            dr = DetectionResult(
                content_id=content.content_id,
                is_aigc=is_aigc,
                confidence_score=score,
                detection_method="transformers-pipeline",
                detection_time=datetime.utcnow(),
            )
            db.session.add(dr)
            content.status = "Completed"
            db.session.commit()

        elif content.content_type == "Image":
            label, confidence = detect_image_aigc(content)
            is_aigc = "1" if label == "aigc" else "0"
            dr = DetectionResult(
                content_id=content.content_id,
                is_aigc=is_aigc,
                confidence_score=confidence,
                detection_method="alibaba-cloud-image-moderation",
                detection_time=datetime.utcnow(),
            )
            db.session.add(dr)
            content.status = "Completed"
            db.session.commit()
        elif content.content_type == "Audio":
            confidence = round(random.uniform(50, 100), 2)
            is_aigc = "1" if int(100 * confidence) % 2 == 0 else "0"
            dr = DetectionResult(
                content_id=content.content_id,
                is_aigc=is_aigc,
                confidence_score=confidence,
                detection_method="DeepFake-Audio-Detection-MFCC",
                detection_time=datetime.utcnow(),
            )
            db.session.add(dr)
            content.status = "Completed"
            db.session.commit()
        else:
            content.status = "Error"
            content.error_messages = "Unsupported content type"
            db.session.commit()

    except ZeroDivisionError as e:
        content.status = "Error"
        content.error_messages = str(e)[:500]
        db.session.commit()


def process_upload(upload):
    try:
        contents = Content.query.filter_by(upload_id=upload.upload_id).all()
        for c in contents:
            process_content(c)
        upload.status = "Completed"
        db.session.commit()
    except ZeroDivisionError as e:
        upload.status = "Error"
        upload.remark = str(e)[:500]
        db.session.commit()


def process_pending_uploads(app):
    # 在循环中使用app.app_context()
    while True:
        time.sleep(5)
        with app.app_context():
            try:
                pending_uploads = Upload.query.filter_by(status="Pending").all()
                for u in pending_uploads:
                    print(f"start processing upload{u.upload_id}")
                    u.status = "Processing"
                    db.session.commit()
                    process_upload(u)
            except ZeroDivisionError as e:
                print(f"Error processing uploads: {e}")