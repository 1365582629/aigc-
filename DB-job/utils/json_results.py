from flask import jsonify

def create_response(message, data=None, success=True, status=200):
    """
    统一返回 JSON 响应格式
    :param message: 响应的消息内容
    :param data: 返回的数据（可以为空）
    :param success: 请求是否成功
    :param status: 请求状态
    :return: 格式化后的 JSON 响应
    """
    response = {
        "message": message,
        "data": data,
        "success": success
    }
    
    return jsonify(response), status 
