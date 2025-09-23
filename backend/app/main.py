from flask import Flask, jsonify
from flask_cors import CORS
from .api import image_understanding, health, camera, chat
import logging

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_app():
    """创建Flask应用实例"""
    app = Flask(__name__)
    
    # 配置CORS
    CORS(app, 
         origins=["*"],
         allow_headers=["*"],
         methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"])
    
    # 注册蓝图
    app.register_blueprint(image_understanding.bp, url_prefix="/api/image")
    app.register_blueprint(health.bp, url_prefix="/api/health")
    app.register_blueprint(camera.bp, url_prefix="/api/camera")
    app.register_blueprint(chat.bp, url_prefix="/api/chat")
    
    @app.route("/")
    def root():
        """根路径欢迎信息"""
        return jsonify({
            "message": "图像理解与多模态对话服务 API",
            "version": "2.0.0",
            "services": [
                "图像分析与理解",
                "多模态对话",
                "摄像头控制",
                "健康检查"
            ],
            "endpoints": [
                "/api/image/analyze",
                "/api/image/analyze/detailed", 
                "/api/image/compare",
                "/api/image/features",
                "/api/chat/multimodal",
                "/api/chat/",
                "/api/camera/init",
                "/api/camera/status",
                "/api/camera/capture",
                "/api/health/"
            ],
            "docs": "Flask应用，无自动文档生成"
        })
    
    return app

if __name__ == '__main__':
    app = create_app()
    app.run(
        host='0.0.0.0',
        port=8000,
        debug=True,
        use_reloader=False  # 禁用自动重载以避免watchdog问题
    )