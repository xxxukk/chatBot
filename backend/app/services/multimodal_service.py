"""
多模态服务
处理图像和文本的结合，生成适合大模型的提示词
"""
import base64
import logging
from typing import Optional, Dict, Any, List
from datetime import datetime
from pydantic import BaseModel

from .llm_service import LLMService
from .mcp_service import MultimodalRequest

logger = logging.getLogger(__name__)

class MultimodalPrompt(BaseModel):
    """多模态提示词模型"""
    system_prompt: str
    user_prompt: str
    image_data: Optional[str] = None
    conversation_context: List[Dict[str, Any]] = []

class MultimodalService:
    """多模态服务类"""
    
    def __init__(self, llm_service: LLMService):
        self.llm_service = llm_service
        
    def create_multimodal_prompt(
        self, 
        text: str, 
        image_data: Optional[str] = None,
        conversation_history: List[Dict[str, Any]] = None
    ) -> MultimodalPrompt:
        """
        创建多模态提示词
        
        Args:
            text: 用户输入的文本
            image_data: base64编码的图像数据
            conversation_history: 对话历史
            
        Returns:
            MultimodalPrompt: 构建的多模态提示词
        """
        
        # 系统提示词模板 - 增强场景分析能力
        system_prompt = """你是一个智能的多模态AI助手，具备强大的场景理解和对话能力。

你的核心能力：
1. 场景感知：能够准确识别和分析当前环境、物体、人物、活动等
2. 情境理解：理解场景中的情境、氛围、可能的需求和问题
3. 智能对话：基于场景信息和用户输入，提供贴合情境的回复
4. 主动建议：根据场景分析，主动提供有用的建议和帮助

当你收到图像时，请按以下步骤分析：
1. 场景识别：识别这是什么场景（如：办公室、厨房、户外、会议室等）
2. 关键元素：识别场景中的重要物体、人物、活动
3. 情境分析：分析当前可能的情况、需求或问题
4. 对话策略：基于场景和用户问题，选择最合适的回复方式

请用中文回答，保持自然、友好且实用的对话风格。"""

        # 构建用户提示词 - 根据是否有图像调整策略
        if image_data:
            user_prompt = f"""【场景分析任务】
用户问题：{text}

我提供了当前场景的图像，请你：

1. 【场景描述】：详细描述你看到的场景，包括：
   - 环境类型（室内/户外，具体场所）
   - 主要物体和布局
   - 人物活动（如果有）
   - 光线、氛围等

2. 【情境分析】：分析当前情境：
   - 这个场景通常用于什么活动？
   - 用户可能面临什么需求或问题？
   - 有什么值得注意的细节？

3. 【智能回复】：结合场景信息回答用户问题：
   - 直接回答用户的问题
   - 提供与场景相关的建议
   - 如果合适，主动提供额外帮助

请确保回复既回答了用户问题，又充分利用了场景信息。"""
        else:
            user_prompt = f"""【文本对话任务】
用户问题：{text}

由于没有场景图像，我将基于文本内容为你提供帮助。请根据用户的问题进行详细、有用的回答。

如果用户的问题涉及到具体场景或环境，你可以：
1. 询问更多细节以更好地帮助用户
2. 提供通用性的建议和解决方案
3. 建议用户提供图像以获得更精准的帮助"""

        # 处理对话历史
        conversation_context = conversation_history or []
        
        return MultimodalPrompt(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            image_data=image_data,
            conversation_context=conversation_context
        )
    
    async def process_multimodal_request(
        self, 
        request: MultimodalRequest,
        conversation_history: List[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        处理多模态请求 - 整合用户输入、场景信息和大模型调用
        
        Args:
            request: 多模态请求数据
            conversation_history: 对话历史
            
        Returns:
            Dict: 处理结果
        """
        try:
            # 创建增强的多模态提示词
            prompt = self.create_multimodal_prompt(
                text=request.text,
                image_data=request.image_data,
                conversation_history=conversation_history
            )
            
            # 构建消息列表
            messages = []
            
            # 添加系统消息
            messages.append({
                "role": "system",
                "content": prompt.system_prompt
            })
            
            # 添加对话历史（保持上下文连续性）
            if conversation_history:
                # 限制历史消息数量，避免token过多
                recent_history = conversation_history[-6:] if len(conversation_history) > 6 else conversation_history
                messages.extend(recent_history)
            
            # 添加当前用户消息
            if prompt.image_data:
                # 多模态消息（文本+图像）- 场景感知对话
                user_message = {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": prompt.user_prompt
                        },
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{prompt.image_data}",
                                "detail": "high"  # 高精度图像分析
                            }
                        }
                    ]
                }
            else:
                # 纯文本消息
                user_message = {
                    "role": "user",
                    "content": prompt.user_prompt
                }
            
            messages.append(user_message)
            
            # 选择合适的模型
            model_name = "gpt-4-vision-preview" if prompt.image_data else "gpt-3.5-turbo"
            
            # 调用大模型API
            response = await self.llm_service.chat_completion(
                messages=messages,
                model=model_name,
                max_tokens=1500,  # 增加token限制以支持详细的场景分析
                temperature=0.7   # 适中的创造性，保持回复的自然性
            )
            
            # 处理响应
            if isinstance(response, tuple):
                response_content, usage_info = response
            else:
                response_content = response
                usage_info = {}
            
            return {
                "success": True,
                "response": response_content,
                "has_image": bool(prompt.image_data),
                "model_used": model_name,
                "usage_info": usage_info,
                "scene_analysis_enabled": bool(prompt.image_data),
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"多模态请求处理失败: {e}")
            return {
                "success": False,
                "error": str(e),
                "has_image": bool(request.image_data),
                "timestamp": datetime.now().isoformat()
            }
    
    def create_image_analysis_prompt(self, analysis_type: str = "general") -> str:
        """
        创建图像分析提示词模板
        
        Args:
            analysis_type: 分析类型 (general, detailed, technical, creative)
            
        Returns:
            str: 提示词模板
        """
        templates = {
            "general": """请分析这张图像，包括：
1. 主要内容和物体
2. 场景和环境
3. 颜色和构图
4. 任何值得注意的细节""",
            
            "detailed": """请对这张图像进行详细分析：
1. 物体识别：列出所有可见的物体和元素
2. 空间关系：描述物体之间的位置关系
3. 视觉特征：颜色、纹理、光线、阴影等
4. 技术参数：构图、角度、景深等
5. 情感表达：图像传达的情感或氛围""",
            
            "technical": """请从技术角度分析这张图像：
1. 拍摄技术：构图、光线、角度等
2. 图像质量：清晰度、色彩饱和度、对比度等
3. 技术问题：是否有模糊、过曝、欠曝等问题
4. 改进建议：如何提升图像质量""",
            
            "creative": """请从创意角度分析这张图像：
1. 艺术价值：美学特征和艺术表现
2. 创意元素：独特的视角或表现手法
3. 情感共鸣：图像引发的情感反应
4. 故事性：图像可能讲述的故事或传达的信息"""
        }
        
        return templates.get(analysis_type, templates["general"])
    
    def validate_image_data(self, image_data: str) -> bool:
        """
        验证图像数据格式
        
        Args:
            image_data: base64编码的图像数据
            
        Returns:
            bool: 验证结果
        """
        try:
            # 尝试解码base64数据
            decoded_data = base64.b64decode(image_data)
            
            # 检查数据长度
            if len(decoded_data) < 100:  # 太小的数据可能不是有效图像
                return False
                
            # 检查图像文件头
            # JPEG: FF D8 FF
            # PNG: 89 50 4E 47
            # GIF: 47 49 46 38
            jpeg_header = decoded_data[:3] == b'\xff\xd8\xff'
            png_header = decoded_data[:4] == b'\x89PNG'
            gif_header = decoded_data[:4] == b'GIF8'
            
            return jpeg_header or png_header or gif_header
            
        except Exception as e:
            logger.error(f"图像数据验证失败: {e}")
            return False