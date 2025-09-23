#!/usr/bin/env python3
"""
摄像头控制API测试脚本
测试摄像头初始化、状态查询、捕获、释放等功能
"""

import requests
import json
import time
import base64
from io import BytesIO
from PIL import Image

# API基础URL
BASE_URL = "http://localhost:8000"

def test_camera_status():
    """测试获取摄像头状态"""
    print("测试获取摄像头状态...")
    try:
        response = requests.get(f"{BASE_URL}/api/camera/status")
        print(f"状态码: {response.status_code}")
        print(f"响应: {response.text}")
        return response.status_code == 200
    except Exception as e:
        print(f"请求失败: {e}")
        return False

def test_available_cameras():
    """测试获取可用摄像头列表"""
    print("测试获取可用摄像头列表...")
    try:
        response = requests.get(f"{BASE_URL}/api/camera/available")
        print(f"状态码: {response.status_code}")
        print(f"响应: {response.text}")
        return response.status_code == 200
    except Exception as e:
        print(f"请求失败: {e}")
        return False

def test_initialize_camera():
    """测试初始化摄像头"""
    print("测试初始化摄像头...")
    try:
        data = {"camera_index": 0}
        response = requests.post(f"{BASE_URL}/api/camera/initialize", json=data)
        print(f"状态码: {response.status_code}")
        print(f"响应: {response.text}")
        return response.status_code == 200
    except Exception as e:
        print(f"请求失败: {e}")
        return False

def test_capture_frame():
    """测试捕获摄像头帧"""
    print("测试捕获摄像头帧...")
    try:
        response = requests.post(f"{BASE_URL}/api/camera/capture", json={"camera_id": 0})
        print(f"状态码: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            if result.get("success") and result.get("data", {}).get("image_base64"):
                print("捕获成功，获得图像数据")
                # 可选：保存图像到文件进行验证
                try:
                    image_data = result["data"]["image_base64"]
                    image_bytes = base64.b64decode(image_data)
                    image = Image.open(BytesIO(image_bytes))
                    image.save("captured_frame.jpg")
                    print("图像已保存为 captured_frame.jpg")
                except Exception as img_e:
                    print(f"保存图像失败: {img_e}")
            else:
                print("捕获失败，未获得图像数据")
        else:
            print(f"响应: {response.text}")
        
        return response.status_code == 200
    except Exception as e:
        print(f"请求失败: {e}")
        return False

def test_release_camera():
    """测试释放摄像头"""
    print("测试释放摄像头...")
    try:
        response = requests.post(f"{BASE_URL}/api/camera/release")
        print(f"状态码: {response.status_code}")
        print(f"响应: {response.text}")
        return response.status_code == 200
    except Exception as e:
        print(f"请求失败: {e}")
        return False

def run_all_tests():
    """运行所有测试"""
    print("开始测试摄像头控制API接口...")
    print("=" * 50)
    
    tests = [
        ("摄像头状态", test_camera_status),
        ("可用摄像头列表", test_available_cameras),
        ("初始化摄像头", test_initialize_camera),
        ("捕获摄像头帧", test_capture_frame),
        ("释放摄像头", test_release_camera),
    ]
    
    results = {}
    
    for test_name, test_func in tests:
        print(f"\n{test_name}...")
        try:
            result = test_func()
            results[test_name] = result
            print()
        except Exception as e:
            print(f"测试 {test_name} 异常: {e}")
            results[test_name] = False
        
        # 在测试之间稍作延迟
        time.sleep(1)
    
    # 输出测试结果汇总
    print("=" * 50)
    print("测试结果汇总:")
    for test_name, result in results.items():
        status = "✓ 通过" if result else "✗ 失败"
        print(f"{test_name}: {status}")
    
    passed = sum(1 for result in results.values() if result)
    total = len(results)
    print(f"\n总计: {passed}/{total} 个测试通过")

if __name__ == "__main__":
    run_all_tests()