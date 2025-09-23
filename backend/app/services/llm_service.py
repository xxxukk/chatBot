import openai
from typing import List, Tuple, Optional, Dict, Any
from ..config import settings
from ..models.chat import ChatMessage
import logging

logger = logging.getLogger(__name__)

class LLMService:
    """大模型服务类"""
    
    def __init__(self):
        """初始化大模型服务"""
        self.client = openai.OpenAI(
            api_key=settings.openai_api_key,
            base_url=settings.openai_base_url
        )
        self.default_model = settings.model_name
        self.default_temperature = settings.temperature
        self.default_max_tokens = settings.max_tokens
    
    async def chat_completion(
        self,
        message: str,
        conversation_history: List[ChatMessage] = None,
        model: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        system_prompt: Optional[str] = None
    ) -> Tuple[str, Dict[str, Any]]:
        """
        调用大模型进行对话补全
        
        Args:
            message: 用户输入消息
            conversation_history: 对话历史
            model: 使用的模型
            temperature: 温度参数
            max_tokens: 最大token数
            system_prompt: 系统提示词
            
        Returns:
            Tuple[str, Dict]: (AI回复, 使用情况统计)
        """
        try:
            # 构建消息列表
            messages = []
            
            # 添加系统提示词
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            else:
                messages.append({
                    "role": "system", 
                    "content": "你是一个有用的AI助手，请用中文回答用户的问题。"
                })
            
            # 添加对话历史
            if conversation_history:
                for msg in conversation_history[-10:]:  # 只保留最近10条消息
                    messages.append({
                        "role": msg.role,
                        "content": msg.content
                    })
            
            # 添加当前用户消息
            messages.append({"role": "user", "content": message})
            
            # 调用OpenAI API
            response = self.client.chat.completions.create(
                model=model or self.default_model,
                messages=messages,
                temperature=temperature or self.default_temperature,
                max_tokens=max_tokens or self.default_max_tokens,
                stream=False
            )
            
            # 提取回复内容
            reply_content = response.choices[0].message.content
            
            # 提取使用情况
            usage_info = {
                "prompt_tokens": response.usage.prompt_tokens,
                "completion_tokens": response.usage.completion_tokens,
                "total_tokens": response.usage.total_tokens
            }
            
            logger.info(f"LLM调用成功，使用token: {usage_info['total_tokens']}")
            
            return reply_content, usage_info
            
        except Exception as e:
            logger.error(f"LLM调用失败: {str(e)}")
            raise Exception(f"大模型调用失败: {str(e)}")
    
    async def stream_chat_completion(
        self,
        message: str,
        conversation_history: List[ChatMessage] = None,
        model: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None
    ):
        """
        流式对话补全（用于实时响应）
        
        Args:
            message: 用户输入消息
            conversation_history: 对话历史
            model: 使用的模型
            temperature: 温度参数
            max_tokens: 最大token数
            
        Yields:
            str: 流式返回的文本片段
        """
        try:
            # 构建消息列表
            messages = []
            messages.append({
                "role": "system", 
                "content": "你是一个有用的AI助手，请用中文回答用户的问题。"
            })
            
            if conversation_history:
                for msg in conversation_history[-10:]:
                    messages.append({
                        "role": msg.role,
                        "content": msg.content
                    })
            
            messages.append({"role": "user", "content": message})
            
            # 流式调用
            stream = self.client.chat.completions.create(
                model=model or self.default_model,
                messages=messages,
                temperature=temperature or self.default_temperature,
                max_tokens=max_tokens or self.default_max_tokens,
                stream=True
            )
            
            for chunk in stream:
                if chunk.choices[0].delta.content is not None:
                    yield chunk.choices[0].delta.content
                    
        except Exception as e:
            logger.error(f"流式LLM调用失败: {str(e)}")
            raise Exception(f"流式大模型调用失败: {str(e)}")
    
    def validate_api_key(self) -> bool:
        """验证API密钥是否有效"""
        try:
            # 发送一个简单的请求来验证API密钥
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": "Hello"}],
                max_tokens=5
            )
            return True
        except Exception as e:
            logger.error(f"API密钥验证失败: {str(e)}")
            return False