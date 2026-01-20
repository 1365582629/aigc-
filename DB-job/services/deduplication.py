# services/deduplication.py
from models.database import db
from models import Upload, Content
from utils import create_response

def handle_deduplication(user_id, md5_hash, content_type, remark, data=None):
    existing_upload = Upload.query.filter_by(md5=md5_hash, status="Completed").first()
    if existing_upload:
        existing_contents = Content.query.filter_by(
            upload_id=existing_upload.upload_id, content_type=content_type
        ).all()

        if existing_contents:
            # 有已完成的重复上传
            # 新建 upload 复制数据
            new_upload = Upload(
                user_id=user_id,
                status="Pending",
                create_by=str(user_id),
                remark=remark[:500],
                md5=md5_hash,
            )
            db.session.add(new_upload)
            db.session.commit()

            for ec in existing_contents:
                new_content = Content(
                    upload_id=new_upload.upload_id,
                    content_type=ec.content_type,
                    data=ec.data,
                    meta_data=ec.meta_data,
                    status="Pending",
                    create_by=str(user_id),
                )
                db.session.add(new_content)
            db.session.commit()

            return create_response("Duplicate upload detected. Data copied from existing upload.",
                    data={"upload_id": new_upload.upload_id}, success=True, status=200)
        else:
            # 没有对应的Content数据，直接在原Upload中添加Content
            if data:
                new_content = Content(
                    upload_id=existing_upload.upload_id,
                    content_type=content_type,
                    data=data,
                    status="Pending",
                    create_by=str(user_id),
                )
                db.session.add(new_content)
                db.session.commit()
                return create_response("Successfully uploaded this file.", data={"upload_id": existing_upload.upload_id}, success=True, status=200) 

    return None