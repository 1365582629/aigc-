# routes/upload_routes.py
import os
import time
import traceback
from flask import Blueprint, \
    request, current_app
from models.database import db
from models import Upload, \
    Content
from config import \
    UPLOAD_DIR_IMAGES, \
    UPLOAD_DIR_TEXTS, \
    UPLOAD_DIR_AUDIOS
from utils import compute_md5, \
    save_file_to_disk, \
    upload_image_to_imagehub, \
    create_response
from services import \
    handle_deduplication
from flask_jwt_extended import \
    jwt_required, \
    get_jwt_identity
import logging
from utils.oss_service import upload_image_to_oss
upload_bp = Blueprint(
    'upload_bp', __name__)


# 配置上传模块的详细日志
def setup_upload_logger():
    """设置上传模块的详细日志"""
    # 创建日志目录
    log_dir = "logs"
    if not os.path.exists(
            log_dir):
        os.makedirs(log_dir)

    # 日志文件名带日期
    import datetime
    log_file = os.path.join(
        log_dir,
        f"upload_{datetime.datetime.now().strftime('%Y%m%d')}.log")

    # 创建 logger
    logger = logging.getLogger(
        'upload')

    # 关键：设置日志级别
    logger.setLevel(
        logging.DEBUG)

    # 防止重复添加处理器 - 更精确的判断
    if logger.handlers:
        # 检查是否已经有文件处理器
        has_file_handler = any(
            isinstance(
                handler,
                logging.FileHandler)
            and handler.baseFilename == log_file
            for handler in
            logger.handlers
        )
        if has_file_handler:
            return logger

    # 清除现有处理器（避免重复）
    logger.handlers.clear()

    # 创建文件处理器
    file_handler = logging.FileHandler(
        log_file,
        encoding='utf-8')
    file_handler.setLevel(
        logging.DEBUG)

    # 创建控制台处理器
    console_handler = logging.StreamHandler()
    console_handler.setLevel(
        logging.INFO)

    # 创建格式化器
    formatter = logging.Formatter(
        '%(asctime)s [%(levelname)s] %(filename)s:%(lineno)d - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )

    file_handler.setFormatter(
        formatter)
    console_handler.setFormatter(
        formatter)

    # 添加处理器到 logger
    logger.addHandler(
        file_handler)
    logger.addHandler(
        console_handler)

    # 记录日志初始化信息
    logger.info("=" * 80)
    logger.info(
        f"上传模块日志初始化 - 日志文件: {log_file}")
    logger.info("=" * 80)

    return logger


# 全局变量，确保只初始化一次
_upload_logger_initialized = False


def get_upload_logger():
    """获取上传日志记录器（单例模式）"""
    global _upload_logger_initialized
    logger = logging.getLogger(
        'upload')

    if not _upload_logger_initialized:
        setup_upload_logger()
        _upload_logger_initialized = True

    return logger


# 使用新的获取方式
upload_logger = get_upload_logger()


# upload_routes.py - 修改图片上传部分
@upload_bp.route("/upload",
                 methods=[
                     "POST"])
@jwt_required()
def upload():
    """文件上传接口"""
    upload_logger.info(
        "=" * 80)
    upload_logger.info(
        "UPLOAD ROUTE: 开始处理上传请求")
    upload_logger.info(
        "=" * 80)

    try:
        user_id = get_jwt_identity()
        upload_logger.info(
            f"用户ID: {user_id}")

        # 检查请求内容类型
        upload_logger.info(
            f"请求Content-Type: {request.content_type}")

        # 详细记录请求信息
        upload_logger.info(
            f"表单数据 keys: {list(request.form.keys())}")
        upload_logger.info(
            f"文件数据 keys: {list(request.files.keys())}")

        # 获取参数
        content_type = request.form.get(
            "content_type")
        remark = request.form.get(
            "remark", "")

        if not content_type:
            upload_logger.error(
                "错误: content_type 参数为空")
            return create_response(
                "缺少 content_type 参数",
                success=False,
                status=422)

        # 检查文件
        if "content_data" not in request.files:
            upload_logger.error(
                "错误: content_data 不在 request.files 中")
            return create_response(
                "请选择要上传的文件",
                success=False,
                status=422)

        content_data_file = \
        request.files[
            "content_data"]

        # 检查文件对象
        upload_logger.info(
            f"文件对象类型: {type(content_data_file)}")
        upload_logger.info(
            f"文件名: {content_data_file.filename}")

        # 获取真实的文件大小
        try:
            # 保存当前位置
            if hasattr(
                    content_data_file,
                    'tell'):
                original_pos = content_data_file.tell()
                upload_logger.debug(
                    f"原始文件指针位置: {original_pos}")

            # 移动到末尾获取大小
            if hasattr(
                    content_data_file,
                    'seek'):
                content_data_file.seek(
                    0,
                    2)  # 移动到文件末尾
                file_size = content_data_file.tell()
                upload_logger.info(
                    f"实际文件大小: {file_size} 字节")

                # 重置到开头
                content_data_file.seek(
                    0)
                upload_logger.debug(
                    "文件指针已重置到开头")
            else:
                file_size = "未知"
                upload_logger.warning(
                    "无法获取文件大小: 缺少 seek/tell 方法")
        except Exception as e:
            upload_logger.warning(
                f"获取文件大小失败: {e}")
            file_size = "未知"

        if content_type == "Image":
            # 调用处理函数
            return handle_image_upload(
                user_id,
                content_data_file,
                content_data_file.filename,
                remark)
        elif content_type == "Text":
            return handle_text_upload(
                user_id,
                content_data_file,
                content_data_file.filename,
                remark)
        elif content_type == "Audio":
            return handle_audio_upload(
                user_id,
                content_data_file,
                content_data_file.filename,
                remark)
        else:
            upload_logger.error(
                f"不支持的内容类型: {content_type}")
            return create_response(
                f"不支持的内容类型: {content_type}",
                success=False,
                status=422)

    except Exception as e:
        upload_logger.error(
            f"上传处理异常: {str(e)}")
        upload_logger.error(
            f"堆栈跟踪:\n{traceback.format_exc()}")
        return create_response(
            f"上传处理失败: {str(e)}",
            success=False,
            status=500)


def handle_image_upload(
        user_id,
        content_data_file,
        filename, remark):
    """处理图片上传"""
    upload_logger.info(
        "开始处理图片上传")
    upload_logger.info(
        f"原始文件名: {filename}")
    upload_logger.info(
        f"用户ID: {user_id}")
    upload_logger.info(
        f"备注: {remark}")

    try:
        # 检查文件扩展名
        allowed_extensions = {
            '.png', '.jpg',
            '.jpeg', '.gif',
            '.bmp', '.webp'}
        file_ext = \
        os.path.splitext(
            filename)[
            1].lower()
        upload_logger.info(
            f"文件扩展名: {file_ext}")

        if file_ext not in allowed_extensions:
            upload_logger.warning(
                f"不支持的文件类型: {file_ext}")
            return create_response(
                f"不支持的文件类型: {file_ext}，请上传图片文件",
                success=False,
                status=422
            )

        # 确保文件指针在开头
        if hasattr(
                content_data_file,
                'seek'):
            content_data_file.seek(
                0)
            upload_logger.debug(
                "已重置文件指针到开头")

        # 创建上传目录
        os.makedirs(
            UPLOAD_DIR_IMAGES,
            exist_ok=True)
        upload_logger.debug(
            f"图片上传目录: {UPLOAD_DIR_IMAGES}")

        # 保存文件到磁盘
        upload_logger.debug(
            "保存文件到磁盘")
        file_path = save_file_to_disk(
            content_data_file,
            UPLOAD_DIR_IMAGES,
            filename)
        upload_logger.debug(
            f"文件保存路径: {file_path}")

        # 检查保存的文件
        if not os.path.exists(
                file_path):
            upload_logger.error(
                f"文件保存失败: {file_path} 不存在")
            return create_response(
                "文件保存失败",
                success=False,
                status=500)

        file_size = os.path.getsize(
            file_path)
        upload_logger.info(
            f"保存的文件大小: {file_size} 字节")

        if file_size == 0:
            upload_logger.warning(
                "文件内容为空")
            os.remove(
                file_path)
            return create_response(
                "文件内容为空",
                success=False,
                status=422)

        # 计算MD5
        upload_logger.debug(
            "计算文件MD5")
        with open(file_path,
                  "rb") as f:
            file_bytes = f.read()

        md5_hash = compute_md5(
            file_bytes)
        upload_logger.info(
            f"文件MD5: {md5_hash}")

        # 重复检查
        upload_logger.debug(
            "进行重复检查")
        dup_response = handle_deduplication(
            user_id, md5_hash,
            "Image", remark)
        if dup_response:
            upload_logger.info(
                "检测到重复文件，返回重复检查结果")
            os.remove(
                file_path)
            return dup_response

        # 上传到 imagehub
        upload_logger.debug(
            "开始上传到 imagehub")
        try:
            image_url, delete_url = upload_image_to_oss(content_data_file, filename)
            upload_logger.info(
                f"imagehub 上传成功 - URL: {image_url}")
            upload_logger.debug(
                f"删除URL: {delete_url}")
        except Exception as imagehub_error:
            upload_logger.error(
                f"上传到 imagehub 失败: {str(imagehub_error)}")
            os.remove(
                file_path)
            return create_response(
                f"上传到图床失败: {str(imagehub_error)}",
                success=False,
                status=422
            )

        # 创建新的upload记录
        upload_logger.debug(
            "创建 Upload 记录")
        new_upload = Upload(
            user_id=user_id,
            status="Pending",
            create_by=str(
                user_id),
            remark=remark[
                   :500],
            md5=md5_hash,
        )
        db.session.add(
            new_upload)
        db.session.flush()  # 获取 upload_id 但不提交
        upload_logger.debug(
            f"Upload 记录创建，upload_id: {new_upload.upload_id}")

        # 创建content记录
        upload_logger.debug(
            "创建 Content 记录")
        new_content = Content(
            upload_id=new_upload.upload_id,
            content_type="Image",
            data=image_url,
            meta_data={
                "filename": filename,
                "delete_url": delete_url},
            status="Pending",
            create_by=str(
                user_id),
        )
        db.session.add(
            new_content)

        # 提交事务
        db.session.commit()
        upload_logger.info(
            f"数据库事务提交成功 - upload_id: {new_upload.upload_id}, content_id: {new_content.content_id}")

        # 删除本地临时文件
        if os.path.exists(
                file_path):
            os.remove(
                file_path)
            upload_logger.debug(
                "删除本地临时文件")

        upload_logger.info(
            "图片上传处理完成")
        return create_response(
            "上传成功",
            data={
                "upload_id": new_upload.upload_id,
                "delete_url": delete_url},
            success=True,
            status=201
        )

    except Exception as e:
        upload_logger.error(
            f"图片上传处理失败: {str(e)}")
        upload_logger.error(
            f"堆栈跟踪:\n{traceback.format_exc()}")

        # 回滚数据库
        try:
            db.session.rollback()
            upload_logger.warning(
                "数据库事务已回滚")
        except Exception as rollback_error:
            upload_logger.error(
                f"回滚失败: {rollback_error}")

        return create_response(
            f"图片上传失败: {str(e)}",
            success=False,
            status=500
        )


def handle_text_upload(
        user_id,
        content_data_file,
        filename, remark):
    """处理文本上传"""
    upload_logger.info(
        "开始处理文本上传")
    upload_logger.info(
        f"原始文件名: {filename}")
    upload_logger.info(
        f"用户ID: {user_id}")
    upload_logger.info(
        f"备注: {remark}")

    try:
        # 检查文件扩展名
        allowed_extensions = {
            '.txt', '.text',
            '.md', '.csv',
            '.json', '.xml',
            '.html', '.htm'}
        file_ext = \
        os.path.splitext(
            filename)[
            1].lower()
        upload_logger.info(
            f"文件扩展名: {file_ext}")

        if file_ext not in allowed_extensions:
            upload_logger.warning(
                f"不支持的文件类型: {file_ext}")
            return create_response(
                f"不支持的文件类型: {file_ext}，请上传文本文件",
                success=False,
                status=422
            )

        # 确保文件指针在开头
        if hasattr(
                content_data_file,
                'seek'):
            content_data_file.seek(
                0)
            upload_logger.debug(
                "已重置文件指针到开头")

        # 创建上传目录
        os.makedirs(
            UPLOAD_DIR_TEXTS,
            exist_ok=True)
        upload_logger.debug(
            f"文本上传目录: {UPLOAD_DIR_TEXTS}")

        # 读取文件内容
        upload_logger.debug(
            "读取文件内容")
        file_bytes = content_data_file.read()

        if len(file_bytes) == 0:
            upload_logger.warning(
                "文件内容为空")
            return create_response(
                "文件内容为空",
                success=False,
                status=422
            )

        # 计算MD5
        upload_logger.debug(
            "计算文件MD5")
        md5_hash = compute_md5(
            file_bytes)
        upload_logger.info(
            f"文件MD5: {md5_hash}")

        # 生成保存文件名
        saved_filename = f"{md5_hash}_{filename}"
        file_path = os.path.join(
            UPLOAD_DIR_TEXTS,
            saved_filename)
        upload_logger.debug(
            f"文件保存路径: {file_path}")

        # 重复检查
        upload_logger.debug(
            "进行重复检查")
        dup_response = handle_deduplication(
            user_id, md5_hash,
            "Text", remark,
            data=file_path)
        if dup_response:
            upload_logger.info(
                "检测到重复文件，返回重复检查结果")
            return dup_response

        # 保存文件
        upload_logger.debug(
            "保存文件到磁盘")
        with open(file_path,
                  "wb") as f:
            f.write(
                file_bytes)

        # 检查保存的文件
        if os.path.exists(
                file_path):
            saved_size = os.path.getsize(
                file_path)
            upload_logger.info(
                f"保存的文件大小: {saved_size} 字节")

        # 创建新的upload记录
        upload_logger.debug(
            "创建 Upload 记录")
        new_upload = Upload(
            user_id=user_id,
            status="Pending",
            create_by=str(
                user_id),
            remark=remark[
                   :500],
            md5=md5_hash,
        )
        db.session.add(
            new_upload)
        db.session.flush()  # 获取 upload_id 但不提交
        upload_logger.debug(
            f"Upload 记录创建，upload_id: {new_upload.upload_id}")

        # 创建content记录
        upload_logger.debug(
            "创建 Content 记录")
        new_content = Content(
            upload_id=new_upload.upload_id,
            content_type="Text",
            data=file_path,
            status="Pending",
            create_by=str(
                user_id),
        )
        db.session.add(
            new_content)

        # 提交事务
        db.session.commit()
        upload_logger.info(
            f"数据库事务提交成功 - upload_id: {new_upload.upload_id}, content_id: {new_content.content_id}")

        upload_logger.info(
            "文本上传处理完成")
        return create_response(
            "上传成功",
            data={
                "upload_id": new_upload.upload_id},
            success=True,
            status=201
        )

    except Exception as e:
        upload_logger.error(
            f"文本上传处理失败: {str(e)}")
        upload_logger.error(
            f"堆栈跟踪:\n{traceback.format_exc()}")

        # 回滚数据库
        try:
            db.session.rollback()
            upload_logger.warning(
                "数据库事务已回滚")
        except Exception as rollback_error:
            upload_logger.error(
                f"回滚失败: {rollback_error}")

        return create_response(
            f"文本上传失败: {str(e)}",
            success=False,
            status=500
        )


def handle_audio_upload(
        user_id,
        content_data_file,
        filename, remark):
    """处理音频上传"""
    upload_logger.info(
        "开始处理音频上传")
    upload_logger.info(
        f"原始文件名: {filename}")
    upload_logger.info(
        f"用户ID: {user_id}")
    upload_logger.info(
        f"备注: {remark}")

    try:
        # 检查文件扩展名
        allowed_extensions = {
            '.mp3', '.wav',
            '.ogg', '.flac',
            '.m4a', '.aac', ''}
        file_ext = \
        os.path.splitext(
            filename)[
            1].lower()
        upload_logger.info(
            f"文件扩展名: {file_ext}")

        if file_ext not in allowed_extensions:
            upload_logger.warning(
                f"不支持的文件类型: {file_ext}")
            return create_response(
                f"不支持的文件类型: {file_ext}，请上传音频文件",
                success=False,
                status=422
            )

        # 确保文件指针在开头
        if hasattr(
                content_data_file,
                'seek'):
            content_data_file.seek(
                0)
            upload_logger.debug(
                "已重置文件指针到开头")

        # 创建上传目录
        os.makedirs(
            UPLOAD_DIR_AUDIOS,
            exist_ok=True)
        upload_logger.debug(
            f"音频上传目录: {UPLOAD_DIR_AUDIOS}")

        # 读取文件内容
        upload_logger.debug(
            "读取文件内容")
        file_bytes = content_data_file.read()

        if len(file_bytes) == 0:
            upload_logger.warning(
                "文件内容为空")
            return create_response(
                "文件内容为空",
                success=False,
                status=422
            )

        # 计算MD5
        upload_logger.debug(
            "计算文件MD5")
        md5_hash = compute_md5(
            file_bytes)
        upload_logger.info(
            f"文件MD5: {md5_hash}")

        # 生成保存文件名
        saved_filename = f"{md5_hash}_{filename}"
        file_path = os.path.join(
            UPLOAD_DIR_AUDIOS,
            saved_filename)
        upload_logger.debug(
            f"文件保存路径: {file_path}")

        # 重复检查
        upload_logger.debug(
            "进行重复检查")
        dup_response = handle_deduplication(
            user_id, md5_hash,
            "Audio", remark,
            data=file_path)
        if dup_response:
            upload_logger.info(
                "检测到重复文件，返回重复检查结果")
            return dup_response

        # 保存文件
        upload_logger.debug(
            "保存文件到磁盘")
        with open(file_path,
                  "wb") as f:
            f.write(
                file_bytes)

        # 检查保存的文件
        if os.path.exists(
                file_path):
            saved_size = os.path.getsize(
                file_path)
            upload_logger.info(
                f"保存的文件大小: {saved_size} 字节")

        # 创建新的upload记录
        upload_logger.debug(
            "创建 Upload 记录")
        new_upload = Upload(
            user_id=user_id,
            status="Pending",
            create_by=str(
                user_id),
            remark=remark[
                   :500],
            md5=md5_hash,
        )
        db.session.add(
            new_upload)
        db.session.flush()  # 获取 upload_id 但不提交
        upload_logger.debug(
            f"Upload 记录创建，upload_id: {new_upload.upload_id}")

        # 创建content记录
        upload_logger.debug(
            "创建 Content 记录")
        new_content = Content(
            upload_id=new_upload.upload_id,
            content_type="Audio",
            data=file_path,
            status="Pending",
            create_by=str(
                user_id),
        )
        db.session.add(
            new_content)

        # 提交事务
        db.session.commit()
        upload_logger.info(
            f"数据库事务提交成功 - upload_id: {new_upload.upload_id}, content_id: {new_content.content_id}")

        upload_logger.info(
            "音频上传处理完成")
        return create_response(
            "上传成功",
            data={
                "upload_id": new_upload.upload_id},
            success=True,
            status=201
        )

    except Exception as e:
        upload_logger.error(
            f"音频上传处理失败: {str(e)}")
        upload_logger.error(
            f"堆栈跟踪:\n{traceback.format_exc()}")

        # 回滚数据库
        try:
            db.session.rollback()
            upload_logger.warning(
                "数据库事务已回滚")
        except Exception as rollback_error:
            upload_logger.error(
                f"回滚失败: {rollback_error}")

        return create_response(
            f"音频上传失败: {str(e)}",
            success=False,
            status=500
        )