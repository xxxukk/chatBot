import requests
import base64
import json
from pathlib import Path

# API基础URL
BASE_URL = "http://localhost:8000"

def create_test_image():
    """创建一个简单的测试图像（Base64编码的1x1像素PNG）"""
    # 1x1像素的透明PNG图像的Base64编码
    test_image_b64 = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChAI9jU77zgAAAABJRU5ErkJggg=="
    return test_image_b64

def test_image_analyze():
    """测试图像分析接口"""
    print("测试图像分析接口...")
    
    url = f"{BASE_URL}/api/image/analyze"
    
    # 使用Form数据而不是JSON
    form_data = {
        "image_base64": create_test_image(),
        "prompt": "请描述这张图片"
    }
    
    try:
        response = requests.post(url, data=form_data)
        print(f"状态码: {response.status_code}")
        print(f"响应: {response.text}")
        return response.status_code == 200
    except Exception as e:
        print(f"请求失败: {e}")
        return False

def test_image_analyze_detailed():
    """测试详细图像分析接口"""
    print("\n测试详细图像分析接口...")
    
    url = f"{BASE_URL}/api/image/analyze/detailed"
    
    # 使用Form数据，修正analysis_type参数
    form_data = {
        "image_base64": create_test_image(),
        "analysis_type": "general"
    }
    
    try:
        response = requests.post(url, data=form_data)
        print(f"状态码: {response.status_code}")
        print(f"响应: {response.text}")
        return response.status_code == 200
    except Exception as e:
        print(f"请求失败: {e}")
        return False

def test_image_compare():
    """测试图像比较接口"""
    print("\n测试图像比较接口...")
    
    url = f"{BASE_URL}/api/image/compare"
    
    # 使用Form数据，修正参数名称
    form_data = {
        "image1_base64": create_test_image(),
        "image2_base64": create_test_image(),
        "comparison_focus": "general"
    }
    
    try:
        response = requests.post(url, data=form_data)
        print(f"状态码: {response.status_code}")
        print(f"响应: {response.text}")
        return response.status_code == 200
    except Exception as e:
        print(f"请求失败: {e}")
        return False

def test_image_extract_features():
    """测试图像特征提取接口"""
    print("\n测试图像特征提取接口...")
    
    url = f"{BASE_URL}/api/image/features"
    
    # 使用Form数据
    form_data = {
        "image_base64": create_test_image()
    }
    
    try:
        response = requests.post(url, data=form_data)
        print(f"状态码: {response.status_code}")
        print(f"响应: {response.text}")
        return response.status_code == 200
    except Exception as e:
        print(f"请求失败: {e}")
        return False

def test_image_health():
    """测试图像服务健康检查"""
    print("\n测试图像服务健康检查...")
    
    url = f"{BASE_URL}/api/image/health"
    
    try:
        response = requests.get(url)
        print(f"状态码: {response.status_code}")
        print(f"响应: {response.text}")
        return response.status_code == 200
    except Exception as e:
        print(f"请求失败: {e}")
        return False

def test_image_service_info():
    """测试图像服务信息接口"""
    print("\n测试图像服务信息接口...")
    
    url = f"{BASE_URL}/api/image/info"
    
    try:
        response = requests.get(url)
        print(f"状态码: {response.status_code}")
        print(f"响应: {response.text}")
        return response.status_code == 200
    except Exception as e:
        print(f"请求失败: {e}")
        return False

def main():
    """运行所有图像理解API测试"""
    print("开始测试图像理解API接口...")
    print("=" * 50)
    
    tests = [
        ("图像分析", test_image_analyze),
        ("详细图像分析", test_image_analyze_detailed),
        ("图像比较", test_image_compare),
        ("特征提取", test_image_extract_features),
        ("健康检查", test_image_health),
        ("服务信息", test_image_service_info)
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