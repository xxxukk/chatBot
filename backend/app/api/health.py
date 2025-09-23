from flask import Blueprint, jsonify
from datetime import datetime

bp = Blueprint('health', __name__)

@bp.route("/")
def health_check():
    """健康检查接口"""
    return jsonify({
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "service": "图像理解AI应用"
    })

@bp.route("/status")
def service_status():
    """服务状态检查"""
    return jsonify({
        "status": "running",
        "version": "2.0.0",
        "timestamp": datetime.now().isoformat(),
        "components": {
            "api": "healthy",
            "database": "not_configured",
            "llm_service": "ready",
            "image_service": "ready",
            "camera_service": "ready"
        }
    })