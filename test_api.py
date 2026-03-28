"""
API 端点测试脚本
"""
import asyncio
import httpx
import time

BASE_URL = "http://localhost:8000"

async def test_api():
    """测试所有 API 端点"""
    print("=" * 70)
    print("API 端点测试开始")
    print("=" * 70)
    
    # 启动 API 服务器
    import subprocess
    import sys
    server = subprocess.Popen(
        [sys.executable, "-c", "import uvicorn; uvicorn.run('api:app', host='127.0.0.1', port=8000)"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )
    
    # 等待服务器启动
    time.sleep(3)
    
    async with httpx.AsyncClient() as client:
        try:
            # 测试1: 根路径
            print("\n[测试1] GET / - 根路径")
            response = await client.get(f"{BASE_URL}/")
            print(f"  状态码: {response.status_code}")
            print(f"  响应: {response.json()}")
            assert response.status_code == 200, "根路径测试失败"
            print("  结果: 通过")
            
            # 测试2: 添加学生
            print("\n[测试2] POST /students - 添加学生")
            new_student = {
                "student_id": "20240003",
                "name": "王五",
                "gender": "男",
                "birth_date": "2006-03",
                "class_name": "高一(1)班",
                "enrollment_year": "2024"
            }
            response = await client.post(f"{BASE_URL}/students", json=new_student)
            print(f"  状态码: {response.status_code}")
            if response.status_code == 201:
                print(f"  响应: {response.json()}")
                print("  结果: 通过")
            else:
                print(f"  错误: {response.text}")
                print("  结果: 失败")
            
            # 测试3: 获取学生列表
            print("\n[测试3] GET /students - 获取学生列表")
            response = await client.get(f"{BASE_URL}/students")
            print(f"  状态码: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(f"  学生数量: {data['count']}")
                print("  结果: 通过")
            else:
                print("  结果: 失败")
            
            # 测试4: 按班级筛选
            print("\n[测试4] GET /students?class_name=高一(1)班 - 按班级筛选")
            response = await client.get(f"{BASE_URL}/students", params={"class_name": "高一(1)班"})
            print(f"  状态码: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(f"  筛选结果数量: {data['count']}")
                print("  结果: 通过")
            else:
                print("  结果: 失败")
            
            # 测试5: 获取单个学生
            print("\n[测试5] GET /students/20240003 - 获取单个学生")
            response = await client.get(f"{BASE_URL}/students/20240003")
            print(f"  状态码: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(f"  学生姓名: {data['data']['name']}")
                print("  结果: 通过")
            else:
                print(f"  错误: {response.text}")
                print("  结果: 失败")
            
            # 测试6: 更新学生信息
            print("\n[测试6] PUT /students/20240003 - 更新学生信息")
            update_data = {
                "name": "王五(改)",
                "class_name": "高一(2)班"
            }
            response = await client.put(f"{BASE_URL}/students/20240003", json=update_data)
            print(f"  状态码: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(f"  更新后姓名: {data['data']['name']}")
                print(f"  更新后班级: {data['data']['class_name']}")
                print("  结果: 通过")
            else:
                print(f"  错误: {response.text}")
                print("  结果: 失败")
            
            # 测试7: 统计信息
            print("\n[测试7] GET /statistics - 获取统计信息")
            response = await client.get(f"{BASE_URL}/statistics")
            print(f"  状态码: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(f"  总人数: {data['data']['total']}")
                print(f"  性别分布: {data['data']['by_gender']}")
                print("  结果: 通过")
            else:
                print("  结果: 失败")
            
            # 测试8: 性能测试 - 并发请求
            print("\n[测试8] 性能测试 - 并发请求")
            start_time = time.time()
            tasks = [client.get(f"{BASE_URL}/students") for _ in range(10)]
            responses = await asyncio.gather(*tasks)
            end_time = time.time()
            success_count = sum(1 for r in responses if r.status_code == 200)
            print(f"  并发请求数: 10")
            print(f"  成功响应数: {success_count}")
            print(f"  总耗时: {end_time - start_time:.3f} 秒")
            print(f"  平均响应时间: {(end_time - start_time)/10*1000:.2f} 毫秒")
            print("  结果: 通过")
            
            # 测试9: 错误输入测试 - 无效学号
            print("\n[测试9] POST /students - 无效学号格式")
            invalid_student = {
                "student_id": "12345",  # 5位，无效
                "name": "测试",
                "gender": "男",
                "birth_date": "2006-01",
                "class_name": "高一(1)班",
                "enrollment_year": "2024"
            }
            response = await client.post(f"{BASE_URL}/students", json=invalid_student)
            print(f"  状态码: {response.status_code}")
            if response.status_code == 400:
                print(f"  错误信息: {response.json()['detail']}")
                print("  结果: 通过（正确拒绝无效输入）")
            else:
                print("  结果: 失败（应拒绝无效学号）")
            
            # 测试10: 获取不存在的学生
            print("\n[测试10] GET /students/99999999 - 不存在的学号")
            response = await client.get(f"{BASE_URL}/students/99999999")
            print(f"  状态码: {response.status_code}")
            if response.status_code == 404:
                print("  结果: 通过（正确返回404）")
            else:
                print("  结果: 失败（应返回404）")
            
            # 测试11: 删除学生
            print("\n[测试11] DELETE /students/20240003 - 删除学生")
            response = await client.delete(f"{BASE_URL}/students/20240003")
            print(f"  状态码: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(f"  删除的学生: {data['deleted_data']['name']}")
                print("  结果: 通过")
            else:
                print(f"  错误: {response.text}")
                print("  结果: 失败")
            
            # 测试12: 删除不存在的学生
            print("\n[测试12] DELETE /students/99999999 - 删除不存在的学生")
            response = await client.delete(f"{BASE_URL}/students/99999999")
            print(f"  状态码: {response.status_code}")
            if response.status_code == 404:
                print("  结果: 通过（正确返回404）")
            else:
                print("  结果: 失败（应返回404）")
            
        except Exception as e:
            print(f"\n[错误] 测试过程中发生异常: {e}")
        finally:
            # 关闭服务器
            server.terminate()
            server.wait()
    
    print("\n" + "=" * 70)
    print("API 端点测试完成")
    print("=" * 70)


if __name__ == "__main__":
    asyncio.run(test_api())