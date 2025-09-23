"""
图像理解服务
基于大模型的图像分析和理解功能
"""
import base64
import io
import logging
from typing import Dict, List, Optional, Any
from PIL import Image
import cv2
import numpy as np
from openai import OpenAI
from ..config import settings

logger = logging.getLogger(__name__)

class ImageUnderstandingService:
    """图像理解服务类"""
    
    def __init__(self):
        """初始化图像理解服务"""
        self.client = OpenAI(api_key=settings.openai_api_key)
        self.supported_formats = ['jpg', 'jpeg', 'png', 'gif', 'bmp', 'webp']
        self.max_image_size = 20 * 1024 * 1024  # 20MB
        
    def validate_image(self, image_data: bytes) -> bool:
        """验证图像数据"""
        try:
            if len(image_data) > self.max_image_size:
                logger.error(f"图像大小超过限制: {len(image_data)} bytes")
                return False
                
            # 尝试打开图像
            image = Image.open(io.BytesIO(image_data))
            format_lower = image.format.lower() if image.format else ''
            
            if format_lower not in self.supported_formats:
                logger.error(f"不支持的图像格式: {image.format}")
                return False
                
            return True
        except Exception as e:
            logger.error(f"图像验证失败: {str(e)}")
            return False
    
    def preprocess_image(self, image_data: bytes, max_size: tuple = (1024, 1024)) -> bytes:
        """预处理图像：调整大小、优化质量"""
        try:
            image = Image.open(io.BytesIO(image_data))
            
            # 如果图像过大，调整大小
            if image.size[0] > max_size[0] or image.size[1] > max_size[1]:
                image.thumbnail(max_size, Image.Resampling.LANCZOS)
                logger.info(f"图像已调整大小至: {image.size}")
            
            # 转换为RGB模式（如果需要）
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            # 保存为JPEG格式以减小文件大小
            output = io.BytesIO()
            image.save(output, format='JPEG', quality=85, optimize=True)
            return output.getvalue()
            
        except Exception as e:
            logger.error(f"图像预处理失败: {str(e)}")
            return image_data
    
    def encode_image_to_base64(self, image_data: bytes) -> str:
        """将图像数据编码为base64字符串"""
        try:
            return base64.b64encode(image_data).decode('utf-8')
        except Exception as e:
            logger.error(f"图像编码失败: {str(e)}")
            raise ValueError("图像编码失败")
    
    def analyze_image_basic(self, image_data: bytes, prompt: str = None) -> Dict[str, Any]:
        """基础图像分析"""
        try:
            # 验证和预处理图像
            if not self.validate_image(image_data):
                raise ValueError("无效的图像数据")
            
            processed_image = self.preprocess_image(image_data)
            base64_image = self.encode_image_to_base64(processed_image)
            
            # 默认提示词
            if not prompt:
                prompt = "请详细描述这张图片的内容，包括主要对象、场景、颜色、构图等信息。"
            
            # 调用GPT-4 Vision API
            response = self.client.chat.completions.create(
                model="gpt-4-vision-preview",
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": prompt},
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/jpeg;base64,{base64_image}",
                                    "detail": "high"
                                }
                            }
                        ]
                    }
                ],
                max_tokens=1000,
                temperature=0.7
            )
            
            analysis_result = response.choices[0].message.content
            
            return {
                "success": True,
                "analysis": analysis_result,
                "model": "gpt-4-vision-preview",
                "prompt_used": prompt
            }
            
        except Exception as e:
            logger.error(f"图像分析失败: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "analysis": None
            }
    
    def analyze_image_detailed(self, image_data: bytes, analysis_type: str = "general") -> Dict[str, Any]:
        """详细图像分析"""
        analysis_prompts = {
            "general": "请对这张图片进行全面分析，包括：1.主要内容和对象 2.场景和环境 3.颜色和光线 4.构图和风格 5.可能的情感或氛围",
            "technical": "请从技术角度分析这张图片：1.拍摄技术（光圈、快门、ISO等） 2.构图技巧 3.后期处理痕迹 4.图像质量评估",
            "artistic": "请从艺术角度分析这张图片：1.艺术风格和流派 2.色彩搭配和运用 3.构图美学 4.情感表达和意境",
            "objects": "请识别并详细描述图片中的所有对象：1.主要对象及其特征 2.对象之间的关系 3.对象的位置和大小 4.对象的状态和动作",
            "text": "请识别并提取图片中的所有文字内容，包括：1.文字内容的完整转录 2.文字的位置和排列 3.字体和样式信息 4.文字的语言类型"
        }
        
        prompt = analysis_prompts.get(analysis_type, analysis_prompts["general"])
        return self.analyze_image_basic(image_data, prompt)
    
    def compare_images(self, image1_data: bytes, image2_data: bytes, comparison_focus: str = "general") -> Dict[str, Any]:
        """比较两张图片"""
        try:
            # 验证两张图片
            if not self.validate_image(image1_data) or not self.validate_image(image2_data):
                raise ValueError("无效的图像数据")
            
            # 预处理图片
            processed_image1 = self.preprocess_image(image1_data)
            processed_image2 = self.preprocess_image(image2_data)
            
            base64_image1 = self.encode_image_to_base64(processed_image1)
            base64_image2 = self.encode_image_to_base64(processed_image2)
            
            comparison_prompts = {
                "general": "请比较这两张图片的异同点，包括内容、风格、色彩、构图等方面的差异。",
                "similarity": "请分析这两张图片的相似性，找出共同点和相似特征。",
                "difference": "请重点分析这两张图片的不同之处，详细说明差异点。",
                "quality": "请比较这两张图片的质量，包括清晰度、色彩、构图等技术指标。"
            }
            
            prompt = comparison_prompts.get(comparison_focus, comparison_prompts["general"])
            
            # 调用GPT-4 Vision API
            response = self.client.chat.completions.create(
                model="gpt-4-vision-preview",
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": prompt},
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/jpeg;base64,{base64_image1}",
                                    "detail": "high"
                                }
                            },
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/jpeg;base64,{base64_image2}",
                                    "detail": "high"
                                }
                            }
                        ]
                    }
                ],
                max_tokens=1500,
                temperature=0.7
            )
            
            comparison_result = response.choices[0].message.content
            
            return {
                "success": True,
                "comparison": comparison_result,
                "model": "gpt-4-vision-preview",
                "comparison_type": comparison_focus
            }
            
        except Exception as e:
            logger.error(f"图像比较失败: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "comparison": None
            }
    
    def extract_image_features(self, image_data: bytes) -> Dict[str, Any]:
        """提取图像特征（使用OpenCV）"""
        try:
            # 将bytes转换为numpy数组
            nparr = np.frombuffer(image_data, np.uint8)
            image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            
            if image is None:
                raise ValueError("无法解码图像")
            
            # 基本信息
            height, width, channels = image.shape
            
            # 颜色统计
            mean_color = np.mean(image, axis=(0, 1))
            
            # 转换为灰度图
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            
            # 计算直方图
            hist = cv2.calcHist([gray], [0], None, [256], [0, 256])
            
            # 边缘检测
            edges = cv2.Canny(gray, 100, 200)
            edge_count = np.count_nonzero(edges)
            
            # 亮度统计
            brightness = np.mean(gray)
            contrast = np.std(gray)
            
            return {
                "success": True,
                "features": {
                    "dimensions": {"width": int(width), "height": int(height), "channels": int(channels)},
                    "color_analysis": {
                        "mean_bgr": [float(mean_color[0]), float(mean_color[1]), float(mean_color[2])],
                        "brightness": float(brightness),
                        "contrast": float(contrast)
                    },
                    "edge_analysis": {
                        "edge_pixel_count": int(edge_count),
                        "edge_density": float(edge_count / (width * height))
                    },
                    "histogram_stats": {
                        "mean": float(np.mean(hist)),
                        "std": float(np.std(hist)),
                        "max": float(np.max(hist)),
                        "min": float(np.min(hist))
                    }
                }
            }
            
        except Exception as e:
            logger.error(f"特征提取失败: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "features": None
            }