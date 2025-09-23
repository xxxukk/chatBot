from typing import Dict, List, Optional
from ..models.chat import ConversationHistory, ChatMessage
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

class ConversationService:
    """对话管理服务类"""
    
    def __init__(self):
        """初始化对话服务"""
        # 使用内存存储对话历史（生产环境建议使用数据库）
        self._conversations: Dict[str, ConversationHistory] = {}
    
    def get_conversation(self, conversation_id: str) -> Optional[ConversationHistory]:
        """
        获取对话历史
        
        Args:
            conversation_id: 对话ID
            
        Returns:
            ConversationHistory: 对话历史对象，如果不存在则返回None
        """
        return self._conversations.get(conversation_id)
    
    def create_conversation(self, conversation_id: str) -> ConversationHistory:
        """
        创建新对话
        
        Args:
            conversation_id: 对话ID
            
        Returns:
            ConversationHistory: 新创建的对话历史对象
        """
        conversation = ConversationHistory(
            conversation_id=conversation_id,
            messages=[],
            created_at=datetime.now(),
            updated_at=datetime.now()
        )
        self._conversations[conversation_id] = conversation
        logger.info(f"创建新对话: {conversation_id}")
        return conversation
    
    def add_message(
        self, 
        conversation_id: str, 
        role: str, 
        content: str
    ) -> ChatMessage:
        """
        向对话添加消息
        
        Args:
            conversation_id: 对话ID
            role: 消息角色 (user, assistant, system)
            content: 消息内容
            
        Returns:
            ChatMessage: 添加的消息对象
        """
        # 获取或创建对话
        conversation = self.get_conversation(conversation_id)
        if not conversation:
            conversation = self.create_conversation(conversation_id)
        
        # 创建新消息
        message = ChatMessage(
            role=role,
            content=content,
            timestamp=datetime.now()
        )
        
        # 添加到对话历史
        conversation.messages.append(message)
        conversation.updated_at = datetime.now()
        
        logger.info(f"向对话 {conversation_id} 添加消息: {role}")
        return message
    
    def get_messages(
        self, 
        conversation_id: str, 
        limit: Optional[int] = None
    ) -> List[ChatMessage]:
        """
        获取对话消息列表
        
        Args:
            conversation_id: 对话ID
            limit: 限制返回的消息数量
            
        Returns:
            List[ChatMessage]: 消息列表
        """
        conversation = self.get_conversation(conversation_id)
        if not conversation:
            return []
        
        messages = conversation.messages
        if limit:
            messages = messages[-limit:]  # 返回最近的N条消息
        
        return messages
    
    def delete_conversation(self, conversation_id: str) -> bool:
        """
        删除对话
        
        Args:
            conversation_id: 对话ID
            
        Returns:
            bool: 删除是否成功
        """
        if conversation_id in self._conversations:
            del self._conversations[conversation_id]
            logger.info(f"删除对话: {conversation_id}")
            return True
        return False
    
    def clear_conversation(self, conversation_id: str) -> bool:
        """
        清空对话消息（保留对话记录）
        
        Args:
            conversation_id: 对话ID
            
        Returns:
            bool: 清空是否成功
        """
        conversation = self.get_conversation(conversation_id)
        if conversation:
            conversation.messages = []
            conversation.updated_at = datetime.now()
            logger.info(f"清空对话消息: {conversation_id}")
            return True
        return False
    
    def get_all_conversations(self) -> List[ConversationHistory]:
        """
        获取所有对话列表
        
        Returns:
            List[ConversationHistory]: 所有对话列表
        """
        return list(self._conversations.values())
    
    def get_conversation_summary(self, conversation_id: str) -> Optional[Dict]:
        """
        获取对话摘要信息
        
        Args:
            conversation_id: 对话ID
            
        Returns:
            Dict: 对话摘要信息
        """
        conversation = self.get_conversation(conversation_id)
        if not conversation:
            return None
        
        return {
            "conversation_id": conversation_id,
            "message_count": len(conversation.messages),
            "created_at": conversation.created_at,
            "updated_at": conversation.updated_at,
            "last_message": conversation.messages[-1].content if conversation.messages else None
        }