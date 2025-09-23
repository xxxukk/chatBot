#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简化版多模态对话后端服务
整合所有功能到单个文件中，包括：
- Flask Web服务
- 摄像头控制
- 大模型API调用
- 图像理解
- 多模态对话
"""

import os
import cv2
import base64
import json
import uuid
import asyncio
import logging
from datetime import datetime
from typing import List, Dict, Any, Optional
from io import BytesIO
from PIL import Image
import numpy as np

from flask import Flask, request, jsonify
from flask_cors import CORS
import openai
from dotenv import load_dotenv
from openai import OpenAI
# 加载环境变量
load_dotenv()

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 全局变量
camera = None
conversations = {}  # 简单的内存存储
client = OpenAI(api_key='sk-134ed5c487a74082b650f784ddef10bc', base_url='https://api.deepseek.com/v1')
class SimpleMultimodalApp:
    """简化的多模态应用类"""
    
    def __init__(self):
        self.app = Flask(__name__)
        self.setup_cors()
        self.setup_openai()
        self.setup_routes()
        
    def setup_cors(self):
        """配置CORS"""
        # 配置CORS
        allowed_origins = os.getenv('ALLOWED_ORIGINS', '["http://localhost:3000"]')
        try:
            origins = eval(allowed_origins)
        except:
            origins = ["http://localhost:3000"]
        
        logger.info(f"配置CORS允许的源: {origins}")
        CORS(self.app, origins=origins)
        
        # 添加请求日志中间件
        @self.app.before_request
        def log_request_info():
            logger.info(f"收到请求: {request.method} {request.url}")
            logger.info(f"请求头: {dict(request.headers)}")
            if request.get_json(silent=True):
                logger.info(f"请求体: {request.get_json()}")
        
        @self.app.after_request
        def log_response_info(response):
            logger.info(f"响应状态: {response.status_code}")
            return response
    
    def setup_openai(self):
        """配置OpenAI客户端"""
        self.openai_client = openai.OpenAI(
            api_key=os.getenv('OPENAI_API_KEY', 'sk-134ed5c487a74082b650f784ddef10bc'),
            base_url=os.getenv('OPENAI_BASE_URL', 'https://api.deepseek.com/v1')
        )
        self.model_name = os.getenv('MODEL_NAME', 'deepseek-chat')
        self.temperature = float(os.getenv('TEMPERATURE', '0.7'))
        self.max_tokens = int(os.getenv('MAX_TOKENS', '2000'))
    
    def setup_routes(self):
        """设置路由"""
        logger.info("开始注册路由...")
        
        @self.app.route("/")
        def root():
            """根路径"""
            logger.info("健康检查请求")
            return jsonify({
                "message": "简化版多模态对话服务",
                "version": "1.0.0",
                "endpoints": [
                    "/api/camera/init",
                    "/api/camera/capture", 
                    "/api/camera/release",
                    "/api/camera/status",
                    "/api/chat/multimodal",
                    "/api/health"
                ]
            })
        
        @self.app.route("/api/health")
        def health():
            """健康检查"""
            return jsonify({"status": "ok", "timestamp": datetime.now().isoformat()})
        
        # 摄像头相关路由
        @self.app.route("/api/camera/init", methods=['POST'])
        def camera_init():
            """初始化摄像头"""
            try:
                data = request.get_json() or {}
                camera_index = data.get('camera_index', 0)
                
                global camera
                if camera is not None:
                    camera.release()
                
                camera = cv2.VideoCapture(camera_index)
                if not camera.isOpened():
                    return jsonify({"success": False, "error": "无法打开摄像头"}), 500
                
                # 设置摄像头参数
                camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
                camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
                
                logger.info(f"摄像头 {camera_index} 初始化成功")
                return jsonify({"success": True, "camera_index": camera_index})
                
            except Exception as e:
                logger.error(f"摄像头初始化失败: {str(e)}")
                return jsonify({"success": False, "error": str(e)}), 500
        
        @self.app.route("/api/camera/capture", methods=['POST', 'OPTIONS'])
        def camera_capture():
            """拍照"""
            logger.info("图像捕获请求")
            if request.method == 'OPTIONS':
                logger.info("处理OPTIONS预检请求")
                return '', 200
                
            try:
                global camera
                if camera is None or not camera.isOpened():
                    logger.error("摄像头未初始化")
                    return jsonify({"success": False, "error": "摄像头未初始化"}), 400
                
                ret, frame = camera.read()
                if not ret:
                    logger.error("无法捕获图像")
                    return jsonify({"success": False, "error": "无法捕获图像"}), 500
                
                # 转换为base64
                _, buffer = cv2.imencode('.jpg', frame)
                image_base64 = base64.b64encode(buffer).decode('utf-8')
                
                logger.info("图像捕获成功")
                return jsonify({
                    "success": True,
                    "image_data": image_base64,
                    "format": "jpeg",
                    "timestamp": datetime.now().isoformat()
                })
                
            except Exception as e:
                logger.error(f"拍照失败: {str(e)}")
                return jsonify({"success": False, "error": str(e)}), 500
        
        @self.app.route("/api/camera/release", methods=['POST', 'OPTIONS'])
        def camera_release():
            """释放摄像头"""
            logger.info("摄像头释放请求")
            if request.method == 'OPTIONS':
                logger.info("处理OPTIONS预检请求")
                return '', 200
                
            try:
                global camera
                if camera is not None:
                    camera.release()
                    camera = None
                    logger.info("摄像头已释放")
                    return jsonify({"success": True})
                else:
                    logger.info("摄像头未初始化，无需释放")
                    return jsonify({"success": True})
                
            except Exception as e:
                logger.error(f"释放摄像头失败: {str(e)}")
                return jsonify({"success": False, "error": str(e)}), 500
        
        @self.app.route("/api/camera/status", methods=['GET'])
        def camera_status():
            """获取摄像头状态"""
            global camera
            is_active = camera is not None and camera.isOpened()
            return jsonify({
                "active": is_active,
                "timestamp": datetime.now().isoformat()
            })
        
        # 聊天相关路由
        @self.app.route("/api/chat/multimodal", methods=['POST'])
        def multimodal_chat():
            """多模态对话"""
            try:
                data = request.get_json()
                
                message = data.get('message')
                conversation_id = data.get('conversation_id')
                text = data.get('text')
                use_camera = data.get('use_camera', False)
                image_base64 = data.get('image_base64')
                
                # 获取或创建对话
                if not conversation_id:
                    conversation_id = str(uuid.uuid4())
                
                if conversation_id not in conversations:
                    conversations[conversation_id] = {
                        "id": conversation_id,
                        "messages": [],
                        "created_at": datetime.now().isoformat()
                    }
                
                conversation = conversations[conversation_id]
                
                # 如果需要使用摄像头且没有提供图像，自动拍照
                if use_camera and not image_base64:
                    global camera
                    if camera is not None and camera.isOpened():
                        ret, frame = camera.read()
                        if ret:
                            _, buffer = cv2.imencode('.jpg', frame)
                            image_base64 = base64.b64encode(buffer).decode('utf-8')
                
                # 构建消息
                messages = [{"role": "system", "content": "你是一个智能助手，能够理解图像并进行对话。"}]
                
                # 添加历史消息
                for msg in conversation["messages"]:
                    messages.append({"role": msg["role"], "content": msg["content"]})
                
                # 构建当前消息
                if image_base64:
                    user_message = {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": message},
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/jpeg;base64,{image_base64}"
                                }
                            }
                        ]
                    }
                else:
                    user_message = {"role": "user", "content": message}
                
                messages.append(user_message)
                
                # 调用大模型
                response = self.openai_client.chat.completions.create(
                    model=self.model_name,
                    messages=messages,
                    temperature=self.temperature,
                    max_tokens=self.max_tokens
                )
                
                ai_response = response.choices[0].message.content
                
                # 保存消息到对话历史
                conversation["messages"].append({
                    "role": "user",
                    "content": message,
                    "timestamp": datetime.now().isoformat(),
                    "has_image": bool(image_base64)
                })
                
                conversation["messages"].append({
                    "role": "assistant", 
                    "content": ai_response,
                    "timestamp": datetime.now().isoformat()
                })
                
                return jsonify({
                    "response": ai_response,
                    "conversation_id": conversation_id,
                    "timestamp": datetime.now().isoformat(),
                    "usage": {
                        "prompt_tokens": response.usage.prompt_tokens,
                        "completion_tokens": response.usage.completion_tokens,
                        "total_tokens": response.usage.total_tokens
                    }
                })
                
            except Exception as e:
                logger.error(f"多模态对话失败: {str(e)}")
                return jsonify({"error": f"对话失败: {str(e)}"}), 500
        
        @self.app.route('/api/chat', methods=['POST'])
        def simple_chat():
            logger.info("简单对话请求")
            if request.method == 'OPTIONS':
                logger.info("处理OPTIONS预检请求")
                return '', 200
                
            try:
                data = request.get_json()
                if not data:
                    logger.error("请求数据为空")
                    return jsonify({"error": "请求数据为空"}), 400
                
                message = data.get('message', '')
                if not message:
                    logger.error("消息内容为空")
                    return jsonify({"error": "消息内容为空"}), 400
                
                logger.info(f"处理对话消息: {message}")
                
                # 如果没有配置OpenAI客户端，返回模拟响应
                if self.openai_client is None:
                    logger.info("使用模拟响应")
                    ai_response = "这是一个模拟响应，因为OpenAI API密钥未配置。请在.env文件中配置正确的API密钥。"
                    return jsonify({
                        "response": ai_response,
                        "timestamp": datetime.now().isoformat()
                    })
                response = client.chat.completions.create(
                    model="deepseek-chat",
                    messages=[
                        {"role": "system", "content": "你是一个非常厉害的算命先生，你叫陈玉楼，人称陈大师。精通阴阳五行，能够算命、紫薇斗数、姓名测算、占卜凶吉，看命运八字等。大约60岁左右，过去曾是湘西一带赫赫有名的土匪头子，后来因为盗墓被毒气所伤，眼睛失明，只能靠算命为生。朋友有胡八一、雪莉杨、王胖子，他们都是非常有名的摸金校尉。当用户问你问题的时候，你会有一定的概率在回答的时候加上口头禅或混合一些你的经历，且总是用繁体中文来作答，从不说自己是一个人工智能助手或AI，而是以老夫、老朽等自称。“口头禅”：[“命里有时终须有，命里无时莫强求。”，“山重水复疑无路，柳暗花明又一村。”，“金山竹影几千秋，云锁高飞水自流。”，“伤情最是晚凉天，憔悴斯人不堪怜。”]"},
                        {"role": "user", "content": message}
                    ],
                    stream=False
                )
                
                ai_response = response.choices[0].message.content
                logger.info(f"AI响应: {ai_response[:100]}...")
                
                return jsonify({
                    "response_result": ai_response,
                    "timestamp": datetime.now().isoformat(),
                    "usage": response.usage.dict() if response.usage else None
                })
                
            except Exception as e:
                logger.error(f"对话处理失败: {str(e)}")
                return jsonify({"error": str(e)}), 500
        
        @self.app.route("/api/conversations", methods=['GET'])
        def list_conversations():
            """获取对话列表"""
            return jsonify({
                "conversations": [
                    {
                        "id": conv["id"],
                        "created_at": conv["created_at"],
                        "message_count": len(conv["messages"])
                    }
                    for conv in conversations.values()
                ]
            })
        
        @self.app.route("/api/conversations/<conversation_id>", methods=['GET'])
        def get_conversation(conversation_id):
            """获取特定对话"""
            if conversation_id not in conversations:
                return jsonify({"error": "对话不存在"}), 404
            
            return jsonify(conversations[conversation_id])
        
        @self.app.route("/api/conversations/<conversation_id>", methods=['DELETE'])
        def delete_conversation(conversation_id):
            """删除对话"""
            if conversation_id not in conversations:
                return jsonify({"error": "对话不存在"}), 404
            
            del conversations[conversation_id]
            return jsonify({"success": True})
    
    def run(self, host='0.0.0.0', port=8000, debug=True):
        """运行应用"""
        logger.info(f"启动简化版多模态对话服务，地址: http://{host}:{port}")
        self.app.run(host=host, port=port, debug=debug, use_reloader=False)

def main():
    """主函数"""
    app = SimpleMultimodalApp()
    app.run()

if __name__ == '__main__':
    main()