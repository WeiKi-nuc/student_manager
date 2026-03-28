"""
简化版 API 测试脚本
使用 requests 进行同步测试
"""
import time
import requests

BASE_URL = "http://127.0.0.1:8000"

def test_api():
    """测试所有 API 端点"""
    print("=" * 70)
    print("API 端点测试开始")
    print("=" * 70)
    
    # 先检查是否有 server 在运行
    try:
        response = requests.get(f"{BASE_URL}/", timeout=2)
        print("发现已运行的服务器")
    except:
        # 启动 API 服务器
        print("启动新服务器...")
        import subprocess
        import sys
        import os
        
        # 使用子进程启动服务器
        server = subprocess.Popen(
            [sys.executable, "api.py"],
            cwd=os.path.dirname(os.path.abspath(__file__)),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        
        # 等待服务器启动
        time.sleep(5)
        
        # 验证服务器启动
        for i in range(5):
            try:
                response = requests.get(f"{BASE_URL}/", timeout=2)
                if response.status_code == 200:
                    print(f"服务器启动成功 (尝试 {i+1} 次)")
                    break
            except:
                time.sleep(1)
        else:
            print("服务器启动失败")
            return
    
    # 开始测试
    session = requests.Session()
    
    # 测试1: 根路径
    print("\n[测试1] GET / - 根路径")
    try:
        response = session.get(f"{BASE_URL}/", timeout=5)
        print(f"  状态码: {response.status_code}")
        print(f"  响应: {response.json()}")
        if response.status_code == 200:
            print("  结果: 通过")
        else:
            print("  结果: 失败")
    except Exception as e:
        print(f"  错误: {e}")
        print("  结果: 失败")
    
    # 测试2: 添加学生
    print("\n[测试2] POST /students - 添加学生")
    new_student = {
        "student_id": "20240004",
        "name": "赵六",
        "gender": "男",
        "birth_date": "2006-03",
        "class_name": "高一(1)班",
        "enrollment_year": "2024"
    }
    try:
        response = session.post(f"{BASE_URL}/students", json=new_student, timeout=5)
        print(f"  状态码: {response.status_code}")
        if response.status_code in [200, 201]:
            print(f"  响应: {response.json()}")
            print("  结果: 通过")
        else:
            print(f"  错误: {response.text}")
            print("  结果: 失败")
    except Exception as e:
        print(f"  错误: {e}")
        print("  结果: 失败")
    
    # 测试3: 获取学生列表
    print("\n[测试3] GET /students - 获取学生列表")
    try:
        response = session.get(f"{BASE_URL}/students", timeout=5)
        print(f"  状态码: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"  学生数量: {data['count']}")
            print("  结果: 通过")
        else:
            print("  结果: 失败")
    except Exception as e:
        print(f"  错误: {e}")
        print("  结果: 失败")
    
    # 测试4: 获取单个学生
    print("\n[测试4] GET /students/20240004 - 获取单个学生")
    try:
        response = session.get(f"{BASE_URL}/students/20240004", timeout=5)
        print(f"  状态码: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"  学生姓名: {data['data']['name']}")
            print("  结果: 通过")
        else:
            print(f"  错误: {response.text}")
            print("  结果: 失败")
    except Exception as e:
        print(f"  错误: {e}")
        print("  结果: 失败")
    
    # 测试5: 更新学生信息
    print("\n[测试5] PUT /students/20240004 - 更新学生信息")
    update_data = {
        "name": "赵六(改)",
        "class_name": "高一(2)班"
    }
    try:
        response = session.put(f"{BASE_URL}/students/20240004", json=update_data, timeout=5)
        print(f"  状态码: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"  更新后姓名: {data['data']['name']}")
            print(f"  更新后班级: {data['data']['class_name']}")
            print("  结果: 通过")
        else:
            print(f"  错误: {response.text}")
            print("  结果: 失败")
    except Exception as e:
        print(f"  错误: {e}")
        print("  结果: 失败")
    
    # 测试6: 统计信息
    print("\n[测试6] GET /statistics - 获取统计信息")
    try:
        response = session.get(f"{BASE_URL}/statistics", timeout=5)
        print(f"  状态码: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"  总人数: {data['data']['total']}")
            print(f"  性别分布: {data['data']['by_gender']}")
            print("  结果: 通过")
        else:
            print("  结果: 失败")
    except Exception as e:
        print(f"  错误: {e}")
        print("  结果: 失败")
    
    # 测试7: 错误输入测试 - 无效学号
    print("\n[测试7] POST /students - 无效学号格式")
    invalid_student = {
        "student_id": "12345",  # 5位，无效
        "name": "测试",
        "gender": "男",
        "birth_date": "2006-01",
        "class_name": "高一(1)班",
        "enrollment_year": "2024"
    }
    try:
        response = session.post(f"{BASE_URL}/students", json=invalid_student, timeout=5)
        print(f"  状态码: {response.status_code}")
        if response.status_code == 400:
            print(f"  错误信息: {response.json()['detail']}")
            print("  结果: 通过（正确拒绝无效输入）")
        else:
            print("  结果: 失败（应拒绝无效学号）")
    except Exception as e:
        print(f"  错误: {e}")
        print("  结果: 失败")
    
    # 测试8: 获取不存在的学生
    print("\n[测试8] GET /students/99999999 - 不存在的学号")
    try:
        response = session.get(f"{BASE_URL}/students/99999999", timeout=5)
        print(f"  状态码: {response.status_code}")
        if response.status_code == 404:
            print("  结果: 通过（正确返回404）")
        else:
            print("  结果: 失败（应返回404）")
    except Exception as e:
        print(f"  错误: {e}")
        print("  结果: 失败")
    
    # 测试9: 删除学生
    print("\n[测试9] DELETE /students/20240004 - 删除学生")
    try:
        response = session.delete(f"{BASE_URL}/students/20240004", timeout=5)
        print(f"  状态码: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"  删除的学生: {data['deleted_data']['name']}")
            print("  结果: 通过")
        else:
            print(f"  错误: {response.text}")
            print("  结果: 失败")
    except Exception as e:
        print(f"  错误: {e}")
        print("  结果: 失败")
    
    print("\n" + "=" * 70)
    print("API 端点测试完成")
    print("=" * 70)
    
    # 清理：删除测试添加的学生
    print("\n[清理] 删除测试数据")
    for sid in ['20240002', '20240003', '20240004']:
        try:
            session.delete(f"{BASE_URL}/students/{sid}", timeout=2)
        except:
            pass


if __name__ == "__main__":
    test_api()