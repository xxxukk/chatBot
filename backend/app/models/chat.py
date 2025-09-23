from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime


class ChatMessage(BaseModel):
    """聊天消息模型"""
    role: str = Field(..., description="消息角色: user, assistant, system")
    content: str = Field(..., description="消息内容")
    timestamp: Optional[datetime] = Field(default_factory=datetime.now, description="时间戳")


class ChatRequest(BaseModel):
    """聊天请求模型"""
    message: str = Field(..., description="用户输入的消息", min_length=1)
    conversation_id: Optional[str] = Field(None, description="对话ID")
    model: Optional[str] = Field("gpt-3.5-turbo", description="使用的模型")
    temperature: Optional[float] = Field(0.7, description="温度参数", ge=0.0, le=2.0)
    max_tokens: Optional[int] = Field(2000, description="最大token数", gt=0)


class ChatResponse(BaseModel):
    """聊天响应模型"""
    message: str = Field(..., description="AI回复的消息")
    conversation_id: str = Field(..., description="对话ID")
    model: str = Field(..., description="使用的模型")
    usage: Optional[dict] = Field(None, description="token使用情况")
    timestamp: datetime = Field(default_factory=datetime.now, description="响应时间戳")


class ConversationHistory(BaseModel):
    """对话历史模型"""
    conversation_id: str = Field(..., description="对话ID")
    messages: List[ChatMessage] = Field(default_factory=list, description="消息列表")
    created_at: datetime = Field(default_factory=datetime.now, description="创建时间")
    updated_at: datetime = Field(default_factory=datetime.now, description="更新时间")