import requests
import json
from pathlib import Path

# API基础URL
BASE_URL = "http://localhost:8000"

def create_test_image():
    """创建一个简单的测试图像（Base64编码的1x1像素PNG）"""
    # 1x1像素的透明PNG图像的Base64编码
    test_image_b64 = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChAI9jU77zgAAAABJRU5ErkJggg=="
    return test_image_b64

def test_multimodal_chat():
    """测试多模态对话接口"""
    print("测试多模态对话接口...")
    
    url = f"{BASE_URL}/api/chat/multimodal"
    
    # 测试数据
    test_data = {
        "message": "请描述这张图片",
        "image_base64": create_test_image(),
        "use_camera": False
    }
    
    try:
        response = requests.post(url, json=test_data)
        print(f"状态码: {response.status_code}")
        print(f"响应: {response.text}")
        return response.status_code == 200
    except Exception as e:
        print(f"请求失败: {e}")
        return False

def test_multimodal_chat_with_conversation():
    """测试带对话历史的多模态对话"""
    print("\n测试带对话历史的多模态对话...")
    
    url = f"{BASE_URL}/api/chat/multimodal"
    
    # 第一次对话
    test_data1 = {
        "message": "你好，我想了解一下这张图片",
        "image_base64": create_test_image(),
        "use_camera": False
    }
    
    try:
        response1 = requests.post(url, json=test_data1)
        print(f"第一次对话状态码: {response1.status_code}")
        
        if response1.status_code == 200:
            response1_data = response1.json()
            conversation_id = response1_data.get("data", {}).get("conversation_id")
            
            if conversation_id:
                # 第二次对话，使用相同的conversation_id
                test_data2 = {
                    "message": "能再详细一点吗？",
                    "conversation_id": conversation_id,
                    "use_camera": False
                }
                
                response2 = requests.post(url, json=test_data2)
                print(f"第二次对话状态码: {response2.status_code}")
                print(f"第二次对话响应: {response2.text}")
                return response2.status_code == 200
        
        return False
    except Exception as e:
        print(f"请求失败: {e}")
        return False

def test_text_chat():
    """测试普通文本对话接口"""
    print("\n测试普通文本对话接口...")
    
    url = f"{BASE_URL}/api/chat/"
    
    test_data = {
        "message": "你好，请介绍一下你自己"
    }
    
    try:
        response = requests.post(url, json=test_data)
        print(f"状态码: {response.status_code}")
        print(f"响应: {response.text}")
        return response.status_code == 200
    except Exception as e:
        print(f"请求失败: {e}")
        return False

def test_conversation_history():
    """测试获取对话历史接口"""
    print("\n测试获取对话历史接口...")
    
    # 先创建一个对话
    chat_url = f"{BASE_URL}/api/chat/"
    test_data = {
        "message": "这是一个测试对话"
    }
    
    try:
        chat_response = requests.post(chat_url, json=test_data)
        if chat_response.status_code == 200:
            chat_data = chat_response.json()
            conversation_id = chat_data.get("data", {}).get("conversation_id")
            
            if conversation_id:
                # 获取对话历史
                history_url = f"{BASE_URL}/api/chat/conversations/{conversation_id}"
                history_response = requests.get(history_url)
                print(f"对话历史状态码: {history_response.status_code}")
                print(f"对话历史响应: {history_response.text}")
                return history_response.status_code == 200
        
        return False
    except Exception as e:
        print(f"请求失败: {e}")
        return False

def test_conversation_list():
    """测试获取对话列表接口"""
    print("\n测试获取对话列表接口...")
    
    url = f"{BASE_URL}/api/chat/conversations"
    
    try:
        response = requests.get(url)
        print(f"状态码: {response.status_code}")
        print(f"响应: {response.text}")
        return response.status_code == 200
    except Exception as e:
        print(f"请求失败: {e}")
        return False

def test_delete_conversation():
    """测试删除对话接口"""
    print("\n测试删除对话接口...")
    
    # 先创建一个对话
    chat_url = f"{BASE_URL}/api/chat/"
    test_data = {
        "message": "这是一个要被删除的测试对话"
    }
    
    try:
        chat_response = requests.post(chat_url, json=test_data)
        if chat_response.status_code == 200:
            chat_data = chat_response.json()
            conversation_id = chat_data.get("data", {}).get("conversation_id")
            
            if conversation_id:
                # 删除对话
                delete_url = f"{BASE_URL}/api/chat/conversations/{conversation_id}"
                delete_response = requests.delete(delete_url)
                print(f"删除对话状态码: {delete_response.status_code}")
                print(f"删除对话响应: {delete_response.text}")
                return delete_response.status_code == 200
        
        return False
    except Exception as e:
        print(f"请求失败: {e}")
        return False

def main():
    """运行所有多模态对话API测试"""
    print("开始测试多模态对话API接口...")
    print("=" * 50)
    
    tests = [
        ("多模态对话", test_multimodal_chat),
        ("带历史的多模态对话", test_multimodal_chat_with_conversation),
        ("普通文本对话", test_text_chat),
        ("对话历史", test_conversation_history),
        ("对话列表", test_conversation_list),
        ("删除对话", test_delete_conversation)
    ]
    
    results = []
    for test_name, test_func in tests:
        try:
            success = test_func()
            results.append((test_name, success))
        except Exception as e:
            print(f"{test_name}测试异常: {e}")
            results.append((test_name, False))
    
    print("\n" + "=" * 50)
    print("测试结果汇总:")
    for test_name, success in results:
        status = "✓ 通过" if success else "✗ 失败"
        print(f"{test_name}: {status}")
    
    passed = sum(1 for _, success in results if success)
    total = len(results)
    print(f"\n总计: {passed}/{total} 个测试通过")

if __name__ == "__main__":
    main()