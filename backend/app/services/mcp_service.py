"""
MCP (Model Context Protocol) Service
用于处理摄像头图像捕获和多模态对话
"""
import asyncio
import base64
import io
import logging
from typing import Optional, Dict, Any, List
from datetime import datetime
import cv2
import numpy as np
from PIL import Image
from pydantic import BaseModel

logger = logging.getLogger(__name__)

class CameraFrame(BaseModel):
    """摄像头帧数据模型"""
    image_data: str  # base64编码的图像数据
    timestamp: datetime
    width: int
    height: int
    format: str = "jpeg"

class MultimodalRequest(BaseModel):
    """多模态请求数据模型"""
    text: str
    image_data: Optional[str] = None  # base64编码的图像
    conversation_id: str
    use_camera: bool = False

class MCPService:
    """MCP服务类，处理摄像头和多模态对话"""
    
    def __init__(self):
        self.camera = None
        self.is_camera_active = False
        self.camera_index = 0
        self.frame_width = 640
        self.frame_height = 480
        
    async def initialize_camera(self, camera_index: int = 0) -> bool:
        """初始化摄像头"""
        try:
            self.camera_index = camera_index
            self.camera = cv2.VideoCapture(camera_index)
            
            if not self.camera.isOpened():
                logger.error(f"无法打开摄像头 {camera_index}")
                return False
                
            # 设置摄像头参数
            self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, self.frame_width)
            self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, self.frame_height)
            self.camera.set(cv2.CAP_PROP_FPS, 30)
            
            self.is_camera_active = True
            logger.info(f"摄像头 {camera_index} 初始化成功")
            return True
            
        except Exception as e:
            logger.error(f"摄像头初始化失败: {e}")
            return False
    
    async def capture_frame(self) -> Optional[CameraFrame]:
        """捕获摄像头帧"""
        if not self.is_camera_active or not self.camera:
            logger.warning("摄像头未激活")
            return None
            
        try:
            ret, frame = self.camera.read()
            if not ret:
                logger.error("无法读取摄像头帧")
                return None
                
            # 转换为RGB格式
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # 转换为PIL图像
            pil_image = Image.fromarray(frame_rgb)
            
            # 编码为base64
            buffer = io.BytesIO()
            pil_image.save(buffer, format='JPEG', quality=85)
            image_data = base64.b64encode(buffer.getvalue()).decode('utf-8')
            
            return CameraFrame(
                image_data=image_data,
                timestamp=datetime.now(),
                width=frame.shape[1],
                height=frame.shape[0],
                format="jpeg"
            )
            
        except Exception as e:
            logger.error(f"捕获摄像头帧失败: {e}")
            return None
    
    async def release_camera(self):
        """释放摄像头资源"""
        if self.camera:
            self.camera.release()
            self.is_camera_active = False
            logger.info("摄像头资源已释放")
    
    def get_camera_status(self) -> Dict[str, Any]:
        """获取摄像头状态"""
        return {
            "is_active": self.is_camera_active,
            "camera_index": self.camera_index,
            "resolution": f"{self.frame_width}x{self.frame_height}",
            "available": self._check_camera_availability()
        }
    
    def get_available_cameras(self) -> List[int]:
        """获取可用摄像头列表"""
        return self._check_camera_availability()
    
    def _check_camera_availability(self) -> List[int]:
        """检查可用的摄像头设备"""
        available_cameras = []
        for i in range(5):  # 检查前5个摄像头索引
            cap = cv2.VideoCapture(i)
            if cap.isOpened():
                available_cameras.append(i)
                cap.release()
        return available_cameras
    
    async def process_image_data(self, image_data: str) -> Optional[str]:
        """处理图像数据，返回处理后的base64编码"""
        try:
            # 解码base64图像
            image_bytes = base64.b64decode(image_data)
            image = Image.open(io.BytesIO(image_bytes))
            
            # 调整图像大小（如果需要）
            max_size = 1024
            if image.width > max_size or image.height > max_size:
                image.thumbnail((max_size, max_size), Image.Resampling.LANCZOS)
            
            # 重新编码
            buffer = io.BytesIO()
            image.save(buffer, format='JPEG', quality=85)
            processed_data = base64.b64encode(buffer.getvalue()).decode('utf-8')
            
            return processed_data
            
        except Exception as e:
            logger.error(f"图像处理失败: {e}")
            return None

# 全局MCP服务实例
mcp_service = MCPService()