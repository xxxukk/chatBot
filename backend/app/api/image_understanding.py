"""
图像理解API路由
提供图像分析、比较、特征提取等功能的REST API接口
"""
from flask import Blueprint, request, jsonify
import logging
from typing import Dict, Any, Optional
import base64
from ..services.image_understanding_service import ImageUnderstandingService

logger = logging.getLogger(__name__)

# 创建蓝图
bp = Blueprint('image_understanding', __name__)

# 初始化服务
image_service = ImageUnderstandingService()

@bp.route('/analyze', methods=['POST'])
def analyze_image():
    """
    图像分析接口
    支持上传图片文件或base64编码的图片数据
    """
    try:
        image_data = None
        
        # 检查是否有上传的文件
        if 'image' in request.files:
            image = request.files['image']
            if image.filename != '':
                # 验证文件类型
                if not any(image.filename.lower().endswith(ext) for ext in ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp']):
                    return jsonify({
                        "error": "不支持的文件格式，请上传 JPG, PNG, GIF, BMP 或 WebP 格式的图片"
                    }), 400
                
                image_data = image.read()
        
        # 检查是否有base64数据
        elif 'image_base64' in request.form:
            image_base64 = request.form['image_base64']
            try:
                # 移除data:image前缀（如果存在）
                if ',' in image_base64:
                    image_base64 = image_base64.split(',')[1]
                
                image_data = base64.b64decode(image_base64)
            except Exception as e:
                logger.error(f"Base64解码失败: {e}")
                return jsonify({"error": "无效的base64图片数据"}), 400
        
        if not image_data:
            return jsonify({"error": "请提供图片文件或base64数据"}), 400
        
        prompt = request.form.get('prompt', '')
        
        # 调用图像分析服务
        result = image_service.analyze_image_basic(image_data, prompt)
        
        return jsonify({
            "success": True,
            "data": result
        })
        
    except Exception as e:
        logger.error(f"图像分析失败: {e}")
        return jsonify({"error": f"图像分析失败: {str(e)}"}), 500

@bp.route('/analyze/detailed', methods=['POST'])
def analyze_image_detailed():
    """
    详细图像分析接口
    支持多种分析类型：general, technical, artistic, objects, text
    """
    try:
        analysis_type = request.form.get('analysis_type', 'general')
        
        # 验证分析类型
        valid_types = ['general', 'technical', 'artistic', 'objects', 'text']
        if analysis_type not in valid_types:
            return jsonify({
                "error": f"无效的分析类型，支持的类型: {', '.join(valid_types)}"
            }), 400
        
        image_data = None
        
        # 获取图像数据
        if 'image' in request.files:
            image = request.files['image']
            if image.filename != '':
                image_data = image.read()
        elif 'image_base64' in request.form:
            image_base64 = request.form['image_base64']
            try:
                if ',' in image_base64:
                    image_base64 = image_base64.split(',')[1]
                image_data = base64.b64decode(image_base64)
            except Exception as e:
                return jsonify({"error": f"Base64解码失败: {str(e)}"}), 400
        
        if not image_data:
            return jsonify({"error": "请提供图片文件或base64编码的图片数据"}), 400
        
        # 调用详细分析服务
        result = image_service.analyze_image_detailed(image_data, analysis_type)
        
        return jsonify({
            "success": True,
            "data": result
        })
            
    except Exception as e:
        logger.error(f"详细图像分析API错误: {str(e)}")
        return jsonify({"error": f"服务器内部错误: {str(e)}"}), 500

@bp.route('/compare', methods=['POST'])
def compare_images():
    """
    图像比较接口
    支持多种比较类型：general, similarity, difference, quality
    """
    try:
        comparison_focus = request.form.get('comparison_focus', 'general')
        
        # 验证比较类型
        valid_types = ['general', 'similarity', 'difference', 'quality']
        if comparison_focus not in valid_types:
            return jsonify({
                "error": f"无效的比较类型，支持的类型: {', '.join(valid_types)}"
            }), 400
        
        image1_data = None
        image2_data = None
        
        # 获取第一张图像数据
        if 'image1' in request.files:
            image1 = request.files['image1']
            if image1.filename != '':
                image1_data = image1.read()
        elif 'image1_base64' in request.form:
            image1_base64 = request.form['image1_base64']
            try:
                if ',' in image1_base64:
                    image1_base64 = image1_base64.split(',')[1]
                image1_data = base64.b64decode(image1_base64)
            except Exception as e:
                return jsonify({"error": f"第一张图片Base64解码失败: {str(e)}"}), 400
        
        # 获取第二张图像数据
        if 'image2' in request.files:
            image2 = request.files['image2']
            if image2.filename != '':
                image2_data = image2.read()
        elif 'image2_base64' in request.form:
            image2_base64 = request.form['image2_base64']
            try:
                if ',' in image2_base64:
                    image2_base64 = image2_base64.split(',')[1]
                image2_data = base64.b64decode(image2_base64)
            except Exception as e:
                return jsonify({"error": f"第二张图片Base64解码失败: {str(e)}"}), 400
        
        if not image1_data or not image2_data:
            return jsonify({"error": "请提供两张图片进行比较"}), 400
        
        # 调用图像比较服务
        result = image_service.compare_images(image1_data, image2_data, comparison_focus)
        
        return jsonify({
            "success": True,
            "data": result
        })
            
    except Exception as e:
        logger.error(f"图像比较API错误: {str(e)}")
        return jsonify({"error": f"服务器内部错误: {str(e)}"}), 500

@bp.route('/features', methods=['POST'])
def extract_features():
    """
    图像特征提取接口
    使用OpenCV提取图像的基本特征
    """
    try:
        image_data = None
        
        # 获取图像数据
        if 'image' in request.files:
            image = request.files['image']
            if image.filename != '':
                image_data = image.read()
        elif 'image_base64' in request.form:
            image_base64 = request.form['image_base64']
            try:
                if ',' in image_base64:
                    image_base64 = image_base64.split(',')[1]
                image_data = base64.b64decode(image_base64)
            except Exception as e:
                return jsonify({"error": f"Base64解码失败: {str(e)}"}), 400
        
        if not image_data:
            return jsonify({"error": "请提供图片文件或base64编码的图片数据"}), 400
        
        # 调用特征提取服务
        result = image_service.extract_image_features(image_data)
        
        return jsonify({
            "success": True,
            "data": result
        })
            
    except Exception as e:
        logger.error(f"特征提取API错误: {str(e)}")
        return jsonify({"error": f"服务器内部错误: {str(e)}"}), 500

@bp.route('/health')
def health_check():
    """健康检查接口"""
    return jsonify({
        "status": "healthy",
        "service": "image_understanding",
        "version": "1.0.0"
    })

@bp.route('/info')
def service_info():
    """服务信息接口"""
    return jsonify({
        "service": "图像理解服务",
        "version": "1.0.0",
        "supported_formats": image_service.supported_formats,
        "max_image_size_mb": image_service.max_image_size / (1024 * 1024),
        "endpoints": {
            "/analyze": "基础图像分析",
            "/analyze/detailed": "详细图像分析",
            "/compare": "图像比较",
            "/features": "特征提取",
            "/health": "健康检查",
            "/info": "服务信息"
        },
        "analysis_types": {
            "general": "通用分析",
            "technical": "技术分析",
            "artistic": "艺术分析",
            "objects": "对象识别",
            "text": "文字识别"
        },
        "comparison_types": {
            "general": "通用比较",
            "similarity": "相似性分析",
            "difference": "差异分析",
            "quality": "质量比较"
        }
    })