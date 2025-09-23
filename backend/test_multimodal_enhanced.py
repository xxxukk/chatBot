#!/usr/bin/env python3
"""
增强版多模态对话功能测试脚本
测试自动拍照、场景分析和智能对话功能
"""
import requests
import json
import time

# API基础URL
BASE_URL = "http://localhost:8000/api/chat"

def test_multimodal_auto_capture():
    """测试自动拍照多模态对话"""
    print("测试自动拍照多模态对话...")
    print("=" * 50)
    
    # 测试数据
    test_cases = [
        {
            "message": "你好，请帮我分析一下当前的环境",
            "description": "基础场景分析测试"
        },
        {
            "message": "这里适合做什么活动？",
            "description": "场景建议测试"
        },
        {
            "message": "我需要整理这个空间，有什么建议吗？",
            "description": "实用建议测试"
        }
    ]
    
    conversation_id = None
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n【测试 {i}】{test_case['description']}")
        print(f"用户输入: {test_case['message']}")
        
        try:
            # 发送多模态对话请求
            payload = {
                "message": test_case["message"],
                "conversation_id": conversation_id,
                "use_camera": False,  # 让API自动处理拍照
                "image_base64": None
            }
            
            response = requests.post(f"{BASE_URL}/multimodal", json=payload)
            
            print(f"状态码: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                if data.get("success"):
                    result_data = data.get("data", {})
                    conversation_id = result_data.get("conversation_id")
                    
                    print(f"✓ 对话成功")
                    print(f"场景信息: {result_data.get('scene_info', '无')}")
                    print(f"是否有图像: {result_data.get('has_image', False)}")
                    print(f"AI回复: {result_data.get('response', '无回复')[:200]}...")
                    
                    if len(result_data.get('response', '')) > 200:
                        print("(回复内容已截断)")
                else:
                    print(f"✗ 对话失败: {data.get('message', '未知错误')}")
            else:
                print(f"✗ 请求失败: {response.text}")
                
        except Exception as e:
            print(f"✗ 测试异常: {e}")
        
        # 等待一下再进行下一个测试
        if i < len(test_cases):
            time.sleep(2)
    
    return conversation_id

def test_conversation_continuity(conversation_id):
    """测试对话连续性"""
    print("\n\n测试对话连续性...")
    print("=" * 50)
    
    if not conversation_id:
        print("✗ 没有有效的对话ID，跳过连续性测试")
        return
    
    follow_up_message = "刚才你提到的建议很好，能详细说说第一个建议吗？"
    
    try:
        payload = {
            "message": follow_up_message,
            "conversation_id": conversation_id,
            "use_camera": False,
            "image_base64": None
        }
        
        response = requests.post(f"{BASE_URL}/multimodal", json=payload)
        
        print(f"用户输入: {follow_up_message}")
        print(f"状态码: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            if data.get("success"):
                result_data = data.get("data", {})
                print(f"✓ 连续对话成功")
                print(f"AI回复: {result_data.get('response', '无回复')[:200]}...")
            else:
                print(f"✗ 连续对话失败: {data.get('message', '未知错误')}")
        else:
            print(f"✗ 请求失败: {response.text}")
            
    except Exception as e:
        print(f"✗ 测试异常: {e}")

def test_text_only_mode():
    """测试纯文本模式"""
    print("\n\n测试纯文本模式...")
    print("=" * 50)
    
    try:
        payload = {
            "message": "请介绍一下多模态AI的应用场景",
            "conversation_id": None,
            "use_camera": False,
            "image_base64": None
        }
        
        response = requests.post(f"{BASE_URL}/multimodal", json=payload)
        
        print(f"用户输入: {payload['message']}")
        print(f"状态码: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            if data.get("success"):
                result_data = data.get("data", {})
                print(f"✓ 纯文本对话成功")
                print(f"场景信息: {result_data.get('scene_info', '无')}")
                print(f"是否有图像: {result_data.get('has_image', False)}")
                print(f"AI回复: {result_data.get('response', '无回复')[:200]}...")
            else:
                print(f"✗ 纯文本对话失败: {data.get('message', '未知错误')}")
        else:
            print(f"✗ 请求失败: {response.text}")
            
    except Exception as e:
        print(f"✗ 测试异常: {e}")

def main():
    """主测试函数"""
    print("开始测试增强版多模态对话功能...")
    print("=" * 60)
    
    # 测试自动拍照多模态对话
    conversation_id = test_multimodal_auto_capture()
    
    # 测试对话连续性
    test_conversation_continuity(conversation_id)
    
    # 测试纯文本模式
    test_text_only_mode()
    
    print("\n" + "=" * 60)
    print("测试完成！")
    print("\n注意事项：")
    print("1. 如果摄像头不可用，系统会自动切换到纯文本模式")
    print("2. 场景分析功能需要有效的图像输入")
    print("3. 对话历史会在同一conversation_id下保持连续性")

if __name__ == "__main__":
    main()