# app.py
from flask import Flask, \
    jsonify
from config import \
    DATABASE_URI, \
    JWT_SECRET_KEY
from models.database import db
from routes import upload_bp, \
    auth_bp, back_bp
from services import \
    process_pending_uploads
from flask_jwt_extended import \
    JWTManager, \
    get_jwt_identity, \
    jwt_required
from flask_cors import CORS
import threading
from datetime import timedelta
import logging
from flask import request, g, \
    current_app
import time
import os
from logging.handlers import \
    RotatingFileHandler
import sys

# 创建 Flask 实例
app = Flask(__name__)

# 配置 CORS - 使用更简单的配置
CORS(app, resources={
    r"/*": {"origins": "*"}})

# 应用配置
app.config[
    "SQLALCHEMY_DATABASE_URI"] = DATABASE_URI
app.config[
    "SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config[
    'JWT_SECRET_KEY'] = JWT_SECRET_KEY
app.config[
    'JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(
    hours=1)

# 初始化扩展
jwt = JWTManager(app)
db.init_app(app)

# 创建数据库表
with app.app_context():
    db.create_all()

# 注册蓝图
app.register_blueprint(
    upload_bp)
app.register_blueprint(
    auth_bp,
    url_prefix='/auth')
app.register_blueprint(
    back_bp,
    url_prefix='/back')


# 配置应用日志
def setup_app_logging():
    """设置应用级别的详细日志"""
    # 创建日志目录
    if not os.path.exists(
            'logs'):
        os.makedirs('logs')

    # 创建应用日志记录器
    app_logger = logging.getLogger(
        'flask.app')
    app_logger.setLevel(
        logging.DEBUG)

    # 清除现有处理器
    for handler in app_logger.handlers[
                   :]:
        app_logger.removeHandler(
            handler)

    # 文件处理器
    file_handler = RotatingFileHandler(
        'logs/flask_app.log',
        maxBytes=10 * 1024 * 1024,
        backupCount=5,
        encoding='utf-8'
    )
    file_handler.setLevel(
        logging.DEBUG)

    # 控制台处理器
    console_handler = logging.StreamHandler(
        sys.stdout)
    console_handler.setLevel(
        logging.INFO)

    # 格式化器
    formatter = logging.Formatter(
        '%(asctime)s [%(levelname)s] %(name)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )

    file_handler.setFormatter(
        formatter)
    console_handler.setFormatter(
        formatter)

    app_logger.addHandler(
        file_handler)
    app_logger.addHandler(
        console_handler)

    return app_logger


# 配置应用日志
app_logger = setup_app_logging()
app.logger = app_logger

# 启动后台线程
threading.Thread(
    target=process_pending_uploads,
    args=(app,),
    daemon=True).start()


# 添加一个简单的请求日志中间件
@app.before_request
def log_request():
    """记录请求信息"""
    g.start_time = time.time()
    app.logger.info(
        f"收到请求: {request.method} {request.path}")

    # 对于上传请求，记录详细信息
    if request.path == '/upload' and request.method == 'POST':
        app.logger.info(
            f"Content-Type: {request.content_type}")
        app.logger.info(
            f"表单字段: {list(request.form.keys())}")
        app.logger.info(
            f"文件字段: {list(request.files.keys())}")

        # 特别检查表单数据
        if not request.form:
            app.logger.warning(
                "警告: request.form 为空！")

        # 检查 content_type 参数
        content_type = request.form.get(
            'content_type')
        if not content_type:
            app.logger.error(
                "错误: content_type 参数缺失")


@app.after_request
def add_cors_headers(
        response):
    """添加 CORS 头部到响应"""
    response.headers.add(
        'Access-Control-Allow-Origin',
        '*')
    response.headers.add(
        'Access-Control-Allow-Headers',
        'Content-Type,Authorization,X-Requested-With')
    response.headers.add(
        'Access-Control-Allow-Methods',
        'GET,POST,PUT,DELETE,OPTIONS,PATCH')
    response.headers.add(
        'Access-Control-Allow-Credentials',
        'true')
    return response


@app.after_request
def log_response(response):
    """记录响应信息"""
    if hasattr(g,
               'start_time'):
        duration = time.time() - g.start_time
        app.logger.info(
            f"请求完成: {request.method} {request.path} - 状态码: {response.status_code} - 耗时: {duration:.3f}s")
    return response


# 错误处理器
@app.errorhandler(404)
def not_found_error(error):
    app.logger.warning(
        f"404错误: {request.method} {request.path}")
    return jsonify(
        {"success": False,
         "message": "请求的资源不存在"}), 404


@app.errorhandler(422)
def unprocessable_entity_error(
        error):
    app.logger.warning(
        f"422错误: {request.method} {request.path}")
    app.logger.warning(
        f"错误详情: {str(error)}")
    return jsonify(
        {"success": False,
         "message": "无法处理的实体"}), 422


@app.errorhandler(500)
def internal_error(error):
    app.logger.error(
        f"500错误: {request.method} {request.path} - {str(error)}")
    return jsonify(
        {"success": False,
         "message": "服务器内部错误"}), 500


# JWT 错误处理器
@jwt.unauthorized_loader
def unauthorized_callback(
        reason):
    app.logger.warning(
        f"JWT未授权: {reason} - {request.path}")
    return jsonify(
        {"success": False,
         "message": "未提供认证令牌"}), 401


@jwt.invalid_token_loader
def invalid_token_callback(
        reason):
    app.logger.warning(
        f"JWT令牌无效: {reason} - {request.path}")
    return jsonify(
        {"success": False,
         "message": "令牌无效"}), 422


@jwt.expired_token_loader
def expired_token_callback(
        jwt_header,
        jwt_payload):
    app.logger.warning(
        f"JWT令牌过期: {request.path}")
    return jsonify(
        {"success": False,
         "message": "令牌已过期"}), 401


# 调试端点
@app.route(
    '/debug/test-token',
    methods=['GET'])
@jwt_required()
def test_token():
    """测试JWT令牌是否有效"""
    user_id = get_jwt_identity()
    return jsonify(
        {"success": True,
         "user_id": user_id})


@app.route(
    '/debug/check-request',
    methods=['POST'])
def check_request():
    """检查请求数据"""
    return jsonify({
        "success": True,
        "content_type": request.content_type,
        "form_data": dict(
            request.form),
        "files": list(
            request.files.keys()),
        "headers": dict(
            request.headers)
    })


@app.route('/')
def index():
    return jsonify({
        "app": "AIGC检测系统",
        "version": "1.0.0",
        "endpoints": {
            "upload": "POST /upload",
            "debug": {
                "test-token": "GET /debug/test-token",
                "check-request": "POST /debug/check-request"
            }
        }
    })


if __name__ == "__main__":
    app.logger.info(
        "应用启动完成")
    app.run(host="0.0.0.0",
            port=5000,
            debug=True)