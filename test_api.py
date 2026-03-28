"""
API 端点测试脚本
"""
import requests
import json
from datetime import datetime

BASE_URL = "http://127.0.0.1:8000"

api_test_results = {
    'passed': 0,
    'failed': 0,
    'errors': []
}


def log_test(test_name, passed, message=""):
    status = "[PASS]" if passed else "[FAIL]"
    print(f"  {status} {test_name}: {message}" if message else f"  {status} {test_name}")
    if passed:
        api_test_results['passed'] += 1
    else:
        api_test_results['failed'] += 1
        api_test_results['errors'].append(f"{test_name}: {message}")


def test_health():
    print("\n--- 健康检查 ---")
    try:
        resp = requests.get(f"{BASE_URL}/health")
        log_test("GET /health", resp.status_code == 200, f"status: {resp.status_code}")
        data = resp.json()
        log_test("健康检查响应", data.get("status") == "healthy", f"data: {data}")
    except Exception as e:
        log_test("GET /health", False, str(e))


def test_create_student():
    print("\n--- 创建学生 ---")
    
    student_data = {
        "student_id": "20240050",
        "name": "API测试学生",
        "gender": "男",
        "birth_date": "2006-03",
        "class_name": "高一(1)班",
        "enrollment_year": "2024"
    }
    
    try:
        resp = requests.post(f"{BASE_URL}/students", json=student_data)
        log_test("POST /students (正常创建)", resp.status_code == 201, 
                 f"status: {resp.status_code}")
        data = resp.json()
        log_test("创建成功响应", data.get("success") == True, f"message: {data.get('message')}")
    except Exception as e:
        log_test("POST /students", False, str(e))
    
    print("\n--- 创建学生(重复学号) ---")
    try:
        resp = requests.post(f"{BASE_URL}/students", json=student_data)
        log_test("POST /students (重复学号)", resp.status_code == 400, 
                 f"应返回400, 实际: {resp.status_code}")
    except Exception as e:
        log_test("POST /students (重复)", False, str(e))
    
    print("\n--- 创建学生(无效数据) ---")
    invalid_data = {
        "student_id": "123",
        "name": "",
        "gender": "未知",
        "birth_date": "2006-13",
        "class_name": "无效班级",
        "enrollment_year": "99"
    }
    try:
        resp = requests.post(f"{BASE_URL}/students", json=invalid_data)
        log_test("POST /students (无效数据)", resp.status_code == 400, 
                 f"应返回400, 实际: {resp.status_code}")
    except Exception as e:
        log_test("POST /students (无效)", False, str(e))


def test_list_students():
    print("\n--- 获取学生列表 ---")
    
    try:
        resp = requests.get(f"{BASE_URL}/students")
        log_test("GET /students", resp.status_code == 200, f"status: {resp.status_code}")
        data = resp.json()
        log_test("学生列表格式", isinstance(data, list), f"记录数: {len(data)}")
    except Exception as e:
        log_test("GET /students", False, str(e))
    
    print("\n--- 按班级过滤 ---")
    try:
        resp = requests.get(f"{BASE_URL}/students?class_name=高一(1)班")
        log_test("GET /students?class_name", resp.status_code == 200, f"status: {resp.status_code}")
        data = resp.json()
        log_test("班级过滤结果", all(s.get("class_name") == "高一(1)班" for s in data) if data else True, 
                 f"找到 {len(data)} 条记录")
    except Exception as e:
        log_test("GET /students?class_name", False, str(e))
    
    print("\n--- 按姓名搜索 ---")
    try:
        resp = requests.get(f"{BASE_URL}/students?name=测试")
        log_test("GET /students?name", resp.status_code == 200, f"status: {resp.status_code}")
        data = resp.json()
        log_test("姓名搜索结果", len(data) >= 0, f"找到 {len(data)} 条记录")
    except Exception as e:
        log_test("GET /students?name", False, str(e))
    
    print("\n--- 排序 ---")
    try:
        resp = requests.get(f"{BASE_URL}/students?sort_by=enrollment_year")
        log_test("GET /students?sort_by", resp.status_code == 200, f"status: {resp.status_code}")
    except Exception as e:
        log_test("GET /students?sort_by", False, str(e))


def test_get_student():
    print("\n--- 获取单个学生 ---")
    
    try:
        resp = requests.get(f"{BASE_URL}/students/20240050")
        log_test("GET /students/{id} (存在)", resp.status_code == 200, f"status: {resp.status_code}")
        data = resp.json()
        log_test("学生数据格式", data.get("student_id") == "20240050", f"name: {data.get('name')}")
    except Exception as e:
        log_test("GET /students/{id}", False, str(e))
    
    print("\n--- 获取不存在学生 ---")
    try:
        resp = requests.get(f"{BASE_URL}/students/99999999")
        log_test("GET /students/{id} (不存在)", resp.status_code == 404, 
                 f"应返回404, 实际: {resp.status_code}")
    except Exception as e:
        log_test("GET /students/{id} (不存在)", False, str(e))


def test_update_student():
    print("\n--- 更新学生信息 ---")
    
    update_data = {"name": "API测试学生-已修改"}
    
    try:
        resp = requests.put(f"{BASE_URL}/students/20240050", json=update_data)
        log_test("PUT /students/{id}", resp.status_code == 200, f"status: {resp.status_code}")
        data = resp.json()
        log_test("更新成功响应", data.get("success") == True, f"message: {data.get('message')}")
    except Exception as e:
        log_test("PUT /students/{id}", False, str(e))
    
    print("\n--- 验证更新结果 ---")
    try:
        resp = requests.get(f"{BASE_URL}/students/20240050")
        data = resp.json()
        log_test("更新后数据验证", data.get("name") == "API测试学生-已修改", 
                 f"新姓名: {data.get('name')}")
    except Exception as e:
        log_test("更新验证", False, str(e))
    
    print("\n--- 更新不存在学生 ---")
    try:
        resp = requests.put(f"{BASE_URL}/students/99999999", json=update_data)
        log_test("PUT /students/{id} (不存在)", resp.status_code == 404, 
                 f"应返回404, 实际: {resp.status_code}")
    except Exception as e:
        log_test("PUT /students/{id} (不存在)", False, str(e))
    
    print("\n--- 更新无效数据 ---")
    try:
        resp = requests.put(f"{BASE_URL}/students/20240050", json={"gender": "无效性别"})
        log_test("PUT /students/{id} (无效数据)", resp.status_code == 400, 
                 f"应返回400, 实际: {resp.status_code}")
    except Exception as e:
        log_test("PUT /students/{id} (无效)", False, str(e))


def test_delete_student():
    print("\n--- 删除学生 ---")
    
    print("\n--- 先创建一个临时学生 ---")
    temp_student = {
        "student_id": "20240099",
        "name": "临时学生",
        "gender": "女",
        "birth_date": "2006-06",
        "class_name": "高一(2)班",
        "enrollment_year": "2024"
    }
    try:
        requests.post(f"{BASE_URL}/students", json=temp_student)
    except:
        pass
    
    try:
        resp = requests.delete(f"{BASE_URL}/students/20240099")
        log_test("DELETE /students/{id}", resp.status_code == 200, f"status: {resp.status_code}")
        data = resp.json()
        log_test("删除成功响应", data.get("success") == True, f"message: {data.get('message')}")
    except Exception as e:
        log_test("DELETE /students/{id}", False, str(e))
    
    print("\n--- 验证删除结果 ---")
    try:
        resp = requests.get(f"{BASE_URL}/students/20240099")
        log_test("删除后查询", resp.status_code == 404, f"应返回404, 实际: {resp.status_code}")
    except Exception as e:
        log_test("删除验证", False, str(e))
    
    print("\n--- 删除不存在学生 ---")
    try:
        resp = requests.delete(f"{BASE_URL}/students/99999999")
        log_test("DELETE /students/{id} (不存在)", resp.status_code == 404, 
                 f"应返回404, 实际: {resp.status_code}")
    except Exception as e:
        log_test("DELETE /students/{id} (不存在)", False, str(e))


def test_statistics():
    print("\n--- 获取统计信息 ---")
    
    try:
        resp = requests.get(f"{BASE_URL}/statistics")
        log_test("GET /statistics", resp.status_code == 200, f"status: {resp.status_code}")
        data = resp.json()
        log_test("统计数据格式", "total" in data and "by_gender" in data, 
                 f"总人数: {data.get('total')}")
        log_test("性别统计", isinstance(data.get("by_gender"), dict), 
                 f"分布: {data.get('by_gender')}")
        log_test("班级统计", isinstance(data.get("by_class"), dict), 
                 f"班级数: {len(data.get('by_class', {}))}")
    except Exception as e:
        log_test("GET /statistics", False, str(e))


def print_summary():
    print("\n" + "=" * 60)
    print("【API 测试报告总结】")
    print("=" * 60)
    total = api_test_results['passed'] + api_test_results['failed']
    pass_rate = (api_test_results['passed'] / total * 100) if total > 0 else 0
    
    print(f"\n总测试数: {total}")
    print(f"通过: {api_test_results['passed']}")
    print(f"失败: {api_test_results['failed']}")
    print(f"通过率: {pass_rate:.1f}%")
    
    if api_test_results['errors']:
        print("\n【失败的测试详情】")
        for error in api_test_results['errors']:
            print(f"  {error}")


def main():
    print("=" * 60)
    print("    学生信息管理系统 - API 端点测试")
    print("    测试时间:", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    print("=" * 60)
    
    try:
        test_health()
        test_create_student()
        test_list_students()
        test_get_student()
        test_update_student()
        test_delete_student()
        test_statistics()
    except requests.exceptions.ConnectionError:
        print("\n[错误] 无法连接到 API 服务器，请确保服务器正在运行")
        print("启动命令: uvicorn api:app --reload")
        return
    
    print_summary()


if __name__ == "__main__":
    main()
