from flask import request, make_response
from flask_cors import CORS
import logging
from functools import wraps

logger = logging.getLogger(__name__)

def log_request_info():
    """记录请求信息的装饰器"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            logger.info(f"收到请求: {request.method} {request.url}")
            logger.info(f"请求头: {dict(request.headers)}")
            
            response = f(*args, **kwargs)
            
            if hasattr(response, 'status_code'):
                logger.info(f"响应状态: {response.status_code}")
            
            return response
        return decorated_function
    return decorator

def setup_cors(app, allowed_origins: list = None):
    """设置CORS配置"""
    
    if allowed_origins is None:
        allowed_origins = ["*"]
    
    # 配置Flask-CORS
    CORS(app, 
         origins=allowed_origins,
         allow_headers=["*"],
         methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
         supports_credentials=True)
    
    @app.after_request
    def after_request(response):
        """添加自定义CORS头"""
        response.headers["Access-Control-Allow-Origin"] = "*"
        response.headers["Access-Control-Allow-Credentials"] = "true"
        response.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE, OPTIONS"
        response.headers["Access-Control-Allow-Headers"] = "*"
        response.headers["Access-Control-Max-Age"] = "86400"
        return response
    
    logger.info(f"CORS配置完成，允许的源: {allowed_origins}")