"""
摄像头API路由
提供摄像头初始化、捕获、状态查询等功能
"""
from flask import Blueprint, request, jsonify
from typing import Dict, Any, Optional
import logging

from ..services.mcp_service import mcp_service, CameraFrame

logger = logging.getLogger(__name__)

bp = Blueprint('camera', __name__)

@bp.route("/init", methods=['POST'])
def initialize_camera():
    """
    初始化摄像头
    
    Args:
        camera_index: 摄像头索引，默认为0
        
    Returns:
        JSON: 初始化结果
    """
    try:
        print("开始摄像头初始化")
        data = request.get_json() or {}
        camera_index = data.get('camera_index', 0)
        print(f"接收到的数据: {data}")
        print(f"摄像头索引: {camera_index}")
        
        # 同步调用异步方法
        import asyncio
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        success = loop.run_until_complete(mcp_service.initialize_camera(camera_index))
        loop.close()
        
        if success:
            return jsonify({
                "success": True,
                "message": "摄像头初始化成功",
                "data": mcp_service.get_camera_status()
            })
        else:
            return jsonify({"error": "摄像头初始化失败"}), 400
            
    except Exception as e:
        logger.error(f"摄像头初始化异常: {e}")
        return jsonify({"error": f"摄像头初始化失败: {str(e)}"}), 500

@bp.route("/status", methods=['GET'])
def get_camera_status():
    """
    获取摄像头状态
    
    Returns:
        JSON: 摄像头状态信息
    """
    try:
        status = mcp_service.get_camera_status()
        return jsonify({
            "success": True,
            "message": "获取摄像头状态成功",
            "data": status
        })
        
    except Exception as e:
        logger.error(f"获取摄像头状态异常: {e}")
        return jsonify({"error": f"获取摄像头状态失败: {str(e)}"}), 500

@bp.route("/capture", methods=['POST'])
def capture_frame():
    """
    捕获摄像头画面
    
    Returns:
        JSON: 捕获的画面数据
    """
    try:
        # 同步调用异步方法
        import asyncio
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        frame = loop.run_until_complete(mcp_service.capture_frame())
        loop.close()
        
        if frame:
            return jsonify({
                "success": True,
                "message": "画面捕获成功",
                "data": {
                    "timestamp": frame.timestamp.isoformat(),
                    "image_data": frame.image_data,
                    "width": frame.width,
                    "height": frame.height,
                    "format": frame.format
                }
            })
        else:
            return jsonify({"error": "画面捕获失败，请检查摄像头状态"}), 400
            
    except Exception as e:
        logger.error(f"画面捕获异常: {e}")
        return jsonify({"error": f"画面捕获失败: {str(e)}"}), 500

@bp.route("/release", methods=['POST'])
def release_camera():
    """
    释放摄像头资源
    
    Returns:
        JSON: 释放结果
    """
    try:
        # 同步调用异步方法
        import asyncio
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.run_until_complete(mcp_service.release_camera())
        loop.close()
        
        return jsonify({
            "success": True,
            "message": "摄像头资源释放成功"
        })
            
    except Exception as e:
        logger.error(f"摄像头释放异常: {e}")
        return jsonify({"error": f"摄像头释放失败: {str(e)}"}), 500

@bp.route("/available", methods=['GET'])
def get_available_cameras():
    """
    获取可用摄像头列表
    
    Returns:
        JSON: 可用摄像头列表
    """
    try:
        cameras = mcp_service.get_available_cameras()
        
        return jsonify({
            "success": True,
            "message": "获取可用摄像头列表成功",
            "data": {
                "cameras": cameras,
                "count": len(cameras)
            }
        })
        
    except Exception as e:
        logger.error(f"获取可用摄像头列表异常: {e}")
        return jsonify({"error": f"获取可用摄像头列表失败: {str(e)}"}), 500