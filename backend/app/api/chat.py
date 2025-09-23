from flask import Blueprint, request, jsonify
from typing import List, Dict, Any, Optional
import logging
import uuid
from datetime import datetime

from ..services.llm_service import LLMService
from ..services.conversation_service import ConversationService
from ..services.multimodal_service import MultimodalService
from ..services.mcp_service import mcp_service

bp = Blueprint('chat', __name__)

# 初始化服务
llm_service = LLMService()
conversation_service = ConversationService()
multimodal_service = MultimodalService(llm_service)

logger = logging.getLogger(__name__)

@bp.route("/multimodal", methods=['POST'])
def multimodal_chat():
    """
    多模态对话接口，支持文本+图像的对话
    自动拍照并分析场景，结合用户输入生成回复
    
    Returns:
        JSON: 对话响应
    """
    try:
        data = request.get_json()
        if not data or not data.get('message'):
            return jsonify({"error": "消息内容不能为空"}), 400
        
        message = data.get('message')
        conversation_id = data.get('conversation_id')
        use_camera = data.get('use_camera', False)
        image_base64 = data.get('image_base64')
        
        # 获取对话历史
        conversation_history = []
        if conversation_id:
            messages = conversation_service.get_messages(conversation_id)
            conversation_history = [{"role": msg.role, "content": msg.content} for msg in messages]
        
        # 自动初始化并拍照获取场景信息
        image_data = None
        scene_info = ""
        
        try:
            # 初始化摄像头
            camera_initialized = mcp_service.initialize_camera()
            if camera_initialized:
                # 捕获图像
                frame = mcp_service.capture_frame()
                if frame and frame.image_base64:
                    image_data = frame.image_base64
                    scene_info = "已成功捕获当前场景图像"
                else:
                    scene_info = "摄像头捕获失败，将进行纯文本对话"
                
                # 释放摄像头资源
                mcp_service.release_camera()
            else:
                scene_info = "摄像头初始化失败，将进行纯文本对话"
        except Exception as camera_error:
            logger.warning(f"摄像头操作异常: {camera_error}")
            scene_info = "摄像头不可用，将进行纯文本对话"
        
        # 如果用户手动提供了图像，优先使用用户提供的图像
        if image_base64:
            image_data = image_base64
            scene_info = "使用用户提供的图像"
        
        # 调用多模态服务
        from ..services.mcp_service import MultimodalRequest
        multimodal_request = MultimodalRequest(
            text=message,
            image_data=image_data,
            conversation_id=conversation_id or str(uuid.uuid4()),
            use_camera=bool(image_data)
        )
        response = multimodal_service.process_multimodal_request(
            request=multimodal_request,
            conversation_history=conversation_history
        )
        
        # 保存对话记录
        if not conversation_id:
            conversation_id = str(uuid.uuid4())
        
        conversation_service.add_message(
            conversation_id=conversation_id,
            role="user",
            content=message
        )
        
        conversation_service.add_message(
            conversation_id=conversation_id,
            role="assistant",
            content=response.get('response', '')
        )
        
        return jsonify({
            "success": True,
            "message": "多模态对话成功",
            "data": {
                "conversation_id": conversation_id,
                "response": response.get('response', ''),
                "scene_info": scene_info,
                "image_analysis": response.get('image_analysis', ''),
                "usage": response.get('usage', {}),
                "timestamp": datetime.now().isoformat()
            }
        })
        
    except Exception as e:
        logger.error(f"多模态对话失败: {e}")
        return jsonify({"error": f"多模态对话失败: {str(e)}"}), 500

@bp.route("/", methods=['POST'])
def chat():
    """
    普通文本对话接口
    
    Returns:
        JSON: 对话响应
    """
    try:
        data = request.get_json()
        if not data or not data.get('message'):
            return jsonify({"error": "消息内容不能为空"}), 400
        
        message = data.get('message')
        conversation_id = data.get('conversation_id')
        
        # 获取对话历史
        conversation_history = []
        if conversation_id:
            messages = conversation_service.get_messages(conversation_id)
            conversation_history = [{"role": msg.role, "content": msg.content} for msg in messages]
        
        # 调用LLM服务
        response, usage_info = llm_service.chat_completion(
            message=message,
            conversation_history=conversation_history
        )
        
        # 保存对话记录
        if not conversation_id:
            conversation_id = str(uuid.uuid4())
        
        conversation_service.add_message(
            conversation_id=conversation_id,
            role="user",
            content=message
        )
        
        conversation_service.add_message(
            conversation_id=conversation_id,
            role="assistant",
            content=response
        )
        
        return jsonify({
            "success": True,
            "message": "对话成功",
            "data": {
                "conversation_id": conversation_id,
                "response": response,
                "usage": usage_info,
                "timestamp": datetime.now().isoformat()
            }
        })
        
    except Exception as e:
        logger.error(f"对话失败: {e}")
        return jsonify({"error": f"对话失败: {str(e)}"}), 500

@bp.route("/conversations/<conversation_id>")
def get_conversation(conversation_id: str):
    """
    获取指定对话的历史记录
    
    Returns:
        JSON: 对话历史
    """
    try:
        messages = conversation_service.get_messages(conversation_id)
        message_list = []
        
        for msg in messages:
            message_list.append({
                "role": msg.role,
                "content": msg.content,
                "timestamp": msg.timestamp.isoformat()
            })
        
        return jsonify({
            "success": True,
            "message": "获取对话历史成功",
            "data": {
                "conversation_id": conversation_id,
                "messages": message_list,
                "count": len(message_list)
            }
        })
        
    except Exception as e:
        logger.error(f"获取对话历史失败: {e}")
        return jsonify({"error": f"获取对话历史失败: {str(e)}"}), 500

@bp.route("/conversations/<conversation_id>", methods=['DELETE'])
def delete_conversation(conversation_id: str):
    """
    删除指定对话
    
    Returns:
        JSON: 删除结果
    """
    try:
        success = conversation_service.delete_conversation(conversation_id)
        
        if success:
            return jsonify({
                "success": True,
                "message": "对话删除成功"
            })
        else:
            return jsonify({"error": "对话不存在或删除失败"}), 404
        
    except Exception as e:
        logger.error(f"删除对话失败: {e}")
        return jsonify({"error": f"删除对话失败: {str(e)}"}), 500

@bp.route("/conversations")
def list_conversations():
    """
    获取所有对话列表
    
    Returns:
        JSON: 对话列表
    """
    try:
        conversations = conversation_service.get_all_conversations()
        conversation_list = []
        
        for conv in conversations:
            conversation_list.append({
                "conversation_id": conv.conversation_id,
                "message_count": len(conv.messages),
                "created_at": conv.created_at.isoformat(),
                "updated_at": conv.updated_at.isoformat(),
                "last_message": conv.messages[-1].content if conv.messages else None
            })
        
        return jsonify({
            "success": True,
            "message": "获取对话列表成功",
            "data": {
                "conversations": conversation_list,
                "count": len(conversation_list)
            }
        })
        
    except Exception as e:
        logger.error(f"获取对话列表失败: {e}")
        return jsonify({"error": f"获取对话列表失败: {str(e)}"}), 500