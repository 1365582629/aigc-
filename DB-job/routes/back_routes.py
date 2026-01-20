from flask_jwt_extended import jwt_required, get_jwt_identity
from flask import Blueprint, \
    jsonify, request, \
    current_app
from models import Upload, Content, DetectionResult, User
from models.database import db
from utils import create_response
from sqlalchemy.orm import sessionmaker
from sqlalchemy import func
import requests
import os

back_bp = Blueprint('back', __name__)


@back_bp.route('/getUploads',
               methods=[
                   'GET'])
@jwt_required()
def get_user_uploads():
    """
    分页查询当前用户的 Upload 记录
    """
    try:
        user_id = get_jwt_identity()
        current_app.logger.info(
            f"[get_user_uploads] 用户 {user_id} 请求上传记录")

        page = request.args.get(
            'page', 1,
            type=int)
        per_page = request.args.get(
            'per_page', 10,
            type=int)
        status = request.args.get(
            'status', None,
            type=str)

        current_app.logger.info(
            f"[get_user_uploads] 参数: page={page}, per_page={per_page}, status={status}")

        user = User.query.filter_by(
            user_id=user_id).first()
        if not user:
            current_app.logger.warning(
                f"[get_user_uploads] 用户 {user_id} 不存在")
            return create_response(
                "用户不存在",
                success=False,
                status=404)

        # 构建查询
        query = Upload.query.filter_by(
            user_id=user_id)
        if status:
            query = query.filter(
                Upload.status == status)

        current_app.logger.info(
            f"[get_user_uploads] 查询条件: user_id={user_id}, status={status}")

        # 执行分页查询
        uploads_paginated = query.order_by(
            Upload.upload_time.desc()).paginate(
            page=page,
            per_page=per_page,
            error_out=False
        )

        current_app.logger.info(
            f"[get_user_uploads] 查询到 {uploads_paginated.total} 条记录，{uploads_paginated.pages} 页")

        results = []
        for upload in uploads_paginated.items:
            contents = Content.query.filter_by(
                upload_id=upload.upload_id).all()
            current_app.logger.info(
                f"[get_user_uploads] 上传 {upload.upload_id} 有 {len(contents)} 个内容")

            for content in contents:
                detection_result = DetectionResult.query.filter_by(
                    content_id=content.content_id).first()
                results.append(
                    {
                        "upload_id": upload.upload_id,
                        "user_name": user.user_name,
                        "upload_status": upload.status,
                        "upload_time": upload.upload_time.isoformat() if upload.upload_time else None,
                        "content_id": content.content_id,
                        "content_type": content.content_type,
                        "content_status": content.status,
                        "is_aigc": detection_result.is_aigc if detection_result else None,
                        "score": str(
                            detection_result.confidence_score) if detection_result else None,
                        "detection_method": detection_result.detection_method if detection_result else None,
                    })

        current_app.logger.info(
            f"[get_user_uploads] 返回 {len(results)} 条结果")

        data = {
            "data": results,
            "page": uploads_paginated.page,
            "per_page": uploads_paginated.per_page,
            "total_pages": uploads_paginated.pages,
            "total_items": uploads_paginated.total
        }

        return create_response(
            "成功", data=data,
            success=True,
            status=200)

    except Exception as e:
        current_app.logger.error(
            f"[get_user_uploads] 错误: {str(e)}",
            exc_info=True)
        return create_response(
            str(e),
            success=False,
            status=500)
    
    
   
     
@back_bp.route('/getContent/<int:content_id>', methods=['GET'])
@jwt_required()
def get_content_by_id(content_id):
    """
    根据 ID 查询 Content 记录
    """
    try:
        user_id = get_jwt_identity()
        content = Content.query.get(content_id)
        
        if not content:
            return create_response("not found", success=False, status=404)
        upload = Upload.query.get(content.upload_id)
        if user_id == upload.user_id:
            return create_response("无权限", success=False, status=403)
        
        data = {
            "content_type": content.content_type,
            "data": content.data
        }
        return create_response("成功", data=data, success=True, status=200)

    except Exception as e:
        return create_response(str(e), success=False, status=500)


@back_bp.route('/deleteContent/<int:content_id>', methods=['DELETE'])
@jwt_required()
def delete_content(content_id):
    try:
        user_id = get_jwt_identity()
        content = Content.query.get(content_id)
        if not content:
            return create_response("Content not found", success=False, status=404)
        
        upload = Upload.query.get(content.upload_id)
        if user_id == upload.user_id:
            return create_response("无权限", success=False, status=403)
        print(upload.md5)
        print(user_id)
        uploads_to_delete = Upload.query.filter_by(md5=upload.md5, user_id=user_id).all()
        print(uploads_to_delete)
        for upload_to_delete in uploads_to_delete:
            content_to_delete = Content.query.filter_by(upload_id=upload_to_delete.upload_id).first()
            # 删除关联的 DetectionResult
            DetectionResult.query.filter_by(content_id=content_to_delete.content_id).delete()
            # 删除 Content
            db.session.delete(content_to_delete)
            # 删除关联的 Upload（如果存在）
            Upload.query.filter_by(upload_id=upload_to_delete.upload_id).delete()
        db.session.commit()
        
        if content.content_type == "Image":
            delete_url = content.meta_dada.detele_url
            response = requests.delete(delete_url)
            if response.status.code != 200:
                db.session.rollback()
                return create_response("删除失败", success=False, status=500)
        else:
            os.remove(content.data)   
        return create_response("Content, associated Upload, and DetectionResult deleted successfully", success=True, status=200)
    except Exception as e:
        db.session.rollback()
        return create_response(str(e), success=False, status=500)
    
    
@back_bp.route('/getContentCnt', methods=['GET'])
@jwt_required()
def get_content_count_by_type():
    try:
        user_id = get_jwt_identity()
        # 查询符合 user_id 的 uploads
        uploads = Upload.query.filter_by(user_id=user_id).all()
        if not uploads:
            return create_response("no uploads", success=False, status=404)
        
        # 获取所有 upload_id
        upload_ids = [upload.upload_id for upload in uploads]
        
         # 查询 content，过滤符合 upload_id 的记录，并按 content_type 分组统计数量
        result = db.session.query(Content.content_type, func.count(Content.content_id).label('content_count'))\
                           .filter(Content.upload_id.in_(upload_ids))\
                           .group_by(Content.content_type).all()

        # 将结果转换为字典形式返回
        content_count = {
            "Image": 0,
            "Text": 0,
            "Audio": 0
        }
        for item in result:
            content_count[item.content_type] = item.content_count

        return create_response("成功", data=content_count, success=True, status=200)
    
    except Exception as e:
        return create_response(str(e), success=False, status=500)
