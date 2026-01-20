# auth_routes.py
from flask import Blueprint, \
    request, jsonify, \
    current_app
from models.database import db
from models import User
from flask_jwt_extended import \
    create_access_token, \
    jwt_required, \
    get_jwt_identity, \
    unset_jwt_cookies
from utils import \
    create_response
import logging
import traceback
import sys
import os
from datetime import datetime

auth_bp = Blueprint('auth',
                    __name__)


# 配置详细日志 - 输出到文件
def setup_auth_logger():
    """设置认证模块的详细日志，输出到文件"""
    # 创建日志目录
    log_dir = "logs"
    if not os.path.exists(
            log_dir):
        os.makedirs(log_dir)

    # 日志文件名带日期
    log_file = os.path.join(
        log_dir,
        f"auth_{datetime.now().strftime('%Y%m%d')}.log")

    # 创建 logger
    logger = logging.getLogger(
        'auth')
    logger.setLevel(
        logging.DEBUG)

    # 防止重复添加处理器
    if logger.handlers:
        return logger

    # 创建文件处理器
    file_handler = logging.FileHandler(
        log_file,
        encoding='utf-8')
    file_handler.setLevel(
        logging.DEBUG)

    # 创建控制台处理器（可选，用于调试）
    console_handler = logging.StreamHandler(
        sys.stdout)
    console_handler.setLevel(
        logging.INFO)  # 控制台只显示 INFO 及以上级别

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
        f"认证模块日志初始化 - 日志文件: {log_file}")
    logger.info("=" * 80)

    return logger


# 获取日志记录器
auth_logger = setup_auth_logger()


# 用户注册
@auth_bp.route('/register',
               methods=[
                   'POST'])
def register():
    """
    用户注册接口
    详细日志记录到文件
    """
    auth_logger.info("=" * 80)
    auth_logger.info(
        "收到注册请求")
    auth_logger.info("=" * 80)

    try:
        # 记录原始请求信息
        auth_logger.debug(
            f"请求方法: {request.method}")
        auth_logger.debug(
            f"请求URL: {request.url}")
        auth_logger.debug(
            f"客户端IP: {request.remote_addr}")
        auth_logger.debug(
            f"请求头: {dict(request.headers)}")

        # 获取请求数据
        data = None
        try:
            data = request.get_json()
            auth_logger.debug(
                f"原始JSON数据: {data}")
        except Exception as json_error:
            auth_logger.error(
                f"JSON解析失败: {json_error}")
            auth_logger.error(
                f"原始请求数据: {request.data.decode('utf-8', errors='ignore') if request.data else '空'}")
            return create_response(
                "请求数据必须是有效的JSON格式",
                success=False,
                status=400)

        if not data:
            auth_logger.warning(
                "请求数据为空")
            return create_response(
                "请求数据不能为空",
                success=False,
                status=400)

        # 提取用户名和密码
        user_name = data.get(
            'user_name')
        password = data.get(
            'password')

        auth_logger.info(
            f"提取参数 - 用户名: '{user_name}', 密码长度: {len(password) if password else 0}")

        # 验证输入
        if not user_name:
            auth_logger.warning(
                "用户名为空")
            return create_response(
                "用户名不能为空",
                success=False,
                status=400)

        if not password:
            auth_logger.warning(
                "密码为空")
            return create_response(
                "密码不能为空",
                success=False,
                status=400)

        # 检查用户名长度
        if len(user_name) < 3:
            auth_logger.warning(
                f"用户名太短: {len(user_name)} 字符")
            return create_response(
                "用户名至少需要3个字符",
                success=False,
                status=400)

        if len(user_name) > 64:
            auth_logger.warning(
                f"用户名太长: {len(user_name)} 字符")
            return create_response(
                "用户名最多64个字符",
                success=False,
                status=400)

        # 检查密码长度
        if len(password) < 6:
            auth_logger.warning(
                f"密码太短: {len(password)} 字符")
            return create_response(
                "密码至少需要6个字符",
                success=False,
                status=400)

        # 检查用户名是否已存在
        auth_logger.debug(
            f"开始查询数据库中是否已存在用户: {user_name}")
        existing_user = None
        try:
            existing_user = User.query.filter_by(
                user_name=user_name).first()
            if existing_user:
                auth_logger.info(
                    f"用户名已存在: {user_name} (用户ID: {existing_user.user_id})")
                return create_response(
                    "用户名已存在",
                    success=False,
                    status=409)
            else:
                auth_logger.debug(
                    f"用户名 '{user_name}' 可用")
        except Exception as query_error:
            auth_logger.error(
                f"数据库查询失败: {query_error}")
            auth_logger.error(
                f"堆栈跟踪:\n{traceback.format_exc()}")
            return create_response(
                "数据库查询失败",
                success=False,
                status=500)

        # 创建新用户
        auth_logger.info(
            f"开始创建新用户: {user_name}")

        try:
            new_user = User(
                user_name=user_name)
            auth_logger.debug(
                f"创建User对象: {new_user}")

            # 设置密码
            auth_logger.debug(
                "调用set_password方法设置密码")
            new_user.set_password(
                password)
            auth_logger.debug(
                f"密码哈希完成: {new_user.password[:50]}... (总长度: {len(new_user.password)})")

            # 添加到数据库会话
            auth_logger.debug(
                "将用户添加到数据库会话")
            db.session.add(
                new_user)

            # 提交事务
            auth_logger.debug(
                "提交数据库事务")
            db.session.commit()

            # 刷新以获取自动生成的ID
            db.session.refresh(
                new_user)

            auth_logger.info(
                f"用户注册成功 - 用户名: {user_name}, 用户ID: {new_user.user_id}")
            auth_logger.debug(
                f"完整用户对象信息: user_id={new_user.user_id}, user_name={new_user.user_name}")

            # 记录成功注册
            return create_response(
                "注册成功",
                success=True,
                status=201)

        except Exception as db_error:
            auth_logger.error(
                f"数据库操作失败: {db_error}")
            auth_logger.error(
                f"详细错误信息:\n{traceback.format_exc()}")

            # 回滚事务
            try:
                db.session.rollback()
                auth_logger.warning(
                    "数据库事务已回滚")
            except Exception as rollback_error:
                auth_logger.error(
                    f"回滚失败: {rollback_error}")

            # 检查是否是唯一约束冲突
            error_str = str(
                db_error)
            if "Duplicate entry" in error_str or "UNIQUE constraint" in error_str or "1062" in error_str:
                auth_logger.error(
                    f"唯一约束冲突: 用户名 '{user_name}' 可能已存在")
                return create_response(
                    "用户名已存在",
                    success=False,
                    status=409)

            # 其他数据库错误
            return create_response(
                f"数据库错误: {str(db_error)}",
                success=False,
                status=500)

    except Exception as general_error:
        auth_logger.critical(
            f"注册过程中发生未捕获的异常: {general_error}")
        auth_logger.critical(
            f"完整堆栈跟踪:\n{traceback.format_exc()}")
        return create_response(
            "服务器内部错误",
            success=False,
            status=500)


# 用户登录
# 用户登录
# 用户登录
@auth_bp.route('/login',
               methods=[
                   'POST'])
def login():
    """
    用户登录接口
    详细日志记录到文件
    """
    auth_logger.info("=" * 80)
    auth_logger.info(
        "收到登录请求")
    auth_logger.info("=" * 80)

    try:
        # 记录请求信息
        auth_logger.debug(
            f"请求方法: {request.method}")
        auth_logger.debug(
            f"请求URL: {request.url}")
        auth_logger.debug(
            f"客户端IP: {request.remote_addr}")

        data = request.get_json()
        auth_logger.debug(
            f"登录请求数据: {data}")

        user_name = data.get(
            'user_name')
        password = data.get(
            'password')

        auth_logger.info(
            f"登录尝试 - 用户名: '{user_name}'")

        if not user_name or not password:
            auth_logger.warning(
                "用户名或密码为空")
            return create_response(
                "用户名和密码不能为空",
                success=False,
                status=400)

        # 查找用户 - 确保正确处理
        auth_logger.debug(
            f"查找用户: {user_name}")
        try:
            user = User.query.filter_by(
                user_name=user_name).first()
        except Exception as query_error:
            auth_logger.error(
                f"数据库查询失败: {query_error}")
            auth_logger.error(
                f"堆栈跟踪:\n{traceback.format_exc()}")
            return create_response(
                "数据库查询失败",
                success=False,
                status=500)

        # 重要：检查 user 是否存在
        if user is None:
            auth_logger.warning(
                f"用户不存在: {user_name}")
            return create_response(
                "用户名或密码错误",
                success=False,
                status=401)

        auth_logger.debug(
            f"找到用户: ID={user.user_id}, 用户名={user.user_name}")

        # 验证密码
        auth_logger.debug(
            "开始验证密码")

        # 确保 user 对象有 check_password 方法
        if hasattr(user,
                   'check_password'):
            if user.check_password(
                    password):
                # 生成 JWT token - 关键修改：将 user_id 转换为字符串
                auth_logger.debug(
                    "密码验证成功，生成JWT token")

                try:
                    # 修改这一行：将 identity 转换为字符串
                    access_token = create_access_token(
                        identity=str(
                            user.user_id))  # 转换为字符串
                except Exception as token_error:
                    auth_logger.error(
                        f"生成JWT令牌失败: {token_error}")
                    return create_response(
                        "生成令牌失败",
                        success=False,
                        status=500)

                # 记录登录成功
                auth_logger.info(
                    f"登录成功 - 用户ID: {user.user_id}, 用户名: {user.user_name}")
                auth_logger.debug(
                    f"生成的Token: {access_token[:50]}...")

                data = {
                    "user_id": user.user_id,
                    "username": user.user_name,
                    "access_token": access_token
                }
                return create_response(
                    "登陆成功",
                    data=data,
                    success=True,
                    status=200)
            else:
                auth_logger.warning(
                    f"密码验证失败 - 用户: {user_name}")
                return create_response(
                    "用户名或密码错误",
                    success=False,
                    status=401)
        else:
            auth_logger.error(
                f"用户对象没有 check_password 方法: {type(user)}")
            return create_response(
                "用户对象异常",
                success=False,
                status=500)

    except Exception as e:
        auth_logger.error(
            f"登录过程中发生错误: {e}")
        auth_logger.error(
            f"堆栈跟踪:\n{traceback.format_exc()}")
        return create_response(
            f"登录失败: {str(e)}",
            success=False,
            status=500)


# 获取用户信息
@auth_bp.route('/getInfo',
               methods=[
                   'GET'])
@jwt_required()
def getInfo():
    """
    获取用户信息接口
    详细日志记录到文件
    """
    try:
        user_id = get_jwt_identity()
        auth_logger.info(
            f"获取用户信息请求 - 用户ID: {user_id}")
        auth_logger.debug(
            f"请求头中的Authorization: {request.headers.get('Authorization', '未提供')}")

        user = User.query.get(
            user_id)
        if user:
            auth_logger.debug(
                f"找到用户: ID={user.user_id}, 用户名={user.user_name}")
            user_data = {
                "user_id": user.user_id,
                "user_name": user.user_name,
            }
            return create_response(
                "成功",
                data=user_data,
                success=True,
                status=200)

        auth_logger.warning(
            f"用户不存在 - 用户ID: {user_id}")
        return create_response(
            "用户不存在",
            success=False,
            status=404)

    except Exception as e:
        auth_logger.error(
            f"获取用户信息失败: {e}")
        auth_logger.error(
            f"堆栈跟踪:\n{traceback.format_exc()}")
        return create_response(
            f"获取用户信息失败: {str(e)}",
            success=False,
            status=500)


# 退出登录
@auth_bp.route('/logout',
               methods=[
                   'POST'])
@jwt_required()
def logout():
    """
    用户退出登录接口
    """
    try:
        user_id = get_jwt_identity()
        auth_logger.info(
            f"用户退出登录 - 用户ID: {user_id}")

        response = create_response(
            "成功",
            success=True,
            status=200)
        unset_jwt_cookies(
            response)

        auth_logger.debug(
            "JWT cookies已清除")
        return response

    except Exception as e:
        auth_logger.error(
            f"退出登录失败: {e}")
        auth_logger.error(
            f"堆栈跟踪:\n{traceback.format_exc()}")
        return create_response(
            f"退出登录失败: {str(e)}",
            success=False,
            status=500)