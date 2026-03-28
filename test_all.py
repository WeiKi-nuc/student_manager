"""
学生信息管理系统综合测试脚本
"""
import os
import sys
import json
import shutil
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core_student import Student, StudentValidator
from data_manager import DataManager
from utils.validators import (
    validate_student_id, validate_name, validate_gender,
    validate_birth_date, validate_class_name, validate_enrollment_year
)

TEST_DATA_DIR = os.path.join(os.path.dirname(__file__), 'test_data')
TEST_STUDENT_FILE = os.path.join(TEST_DATA_DIR, 'students.json')

test_results = {
    'passed': 0,
    'failed': 0,
    'errors': []
}


def log_test(category, test_name, passed, message=""):
    global test_results
    status = "[PASS]" if passed else "[FAIL]"
    print(f"  {status} {test_name}: {message}" if message else f"  {status} {test_name}")
    if passed:
        test_results['passed'] += 1
    else:
        test_results['failed'] += 1
        test_results['errors'].append(f"[{category}] {test_name}: {message}")


def setup_test_env():
    if os.path.exists(TEST_DATA_DIR):
        shutil.rmtree(TEST_DATA_DIR)
    os.makedirs(TEST_DATA_DIR)
    
    original_data_dir = os.path.join(os.path.dirname(__file__), 'source_data')
    original_file = os.path.join(original_data_dir, 'students.json')
    if os.path.exists(original_file):
        shutil.copy(original_file, TEST_STUDENT_FILE)
    else:
        with open(TEST_STUDENT_FILE, 'w', encoding='utf-8') as f:
            json.dump({}, f)
    
    import utils.config as config
    config.DATA_DIR = TEST_DATA_DIR
    config.STUDENT_FILE = TEST_STUDENT_FILE


def test_validators():
    print("\n" + "=" * 60)
    print("【验证器测试】")
    print("=" * 60)
    
    print("\n--- 学号验证 ---")
    valid, msg = validate_student_id("20240001")
    log_test("验证器", "有效学号(8位数字)", valid, msg)
    
    valid, msg = validate_student_id("")
    log_test("验证器", "空学号", not valid, "应拒绝空值")
    
    valid, msg = validate_student_id("123")
    log_test("验证器", "学号位数不足", not valid, "应拒绝少于8位")
    
    valid, msg = validate_student_id("123456789")
    log_test("验证器", "学号位数过多", not valid, "应拒绝多于8位")
    
    valid, msg = validate_student_id("abcdefgh")
    log_test("验证器", "学号含字母", not valid, "应拒绝非数字")
    
    valid, msg = validate_student_id("2024abc1")
    log_test("验证器", "学号含混合字符", not valid, "应拒绝混合字符")
    
    print("\n--- 姓名验证 ---")
    valid, msg = validate_name("张三")
    log_test("验证器", "有效姓名", valid, msg)
    
    valid, msg = validate_name("")
    log_test("验证器", "空姓名", not valid, "应拒绝空值")
    
    valid, msg = validate_name("   ")
    log_test("验证器", "纯空格姓名", not valid, "应拒绝纯空格")
    
    valid, msg = validate_name("a" * 21)
    log_test("验证器", "超长姓名", not valid, "应拒绝超过20字符")
    
    valid, msg = validate_name("a" * 20)
    log_test("验证器", "最大长度姓名", valid, "应接受20字符")
    
    print("\n--- 性别验证 ---")
    valid, msg = validate_gender("男")
    log_test("验证器", "有效性别(男)", valid, msg)
    
    valid, msg = validate_gender("女")
    log_test("验证器", "有效性别(女)", valid, msg)
    
    valid, msg = validate_gender("其他")
    log_test("验证器", "有效性别(其他)", valid, msg)
    
    valid, msg = validate_gender("未知")
    log_test("验证器", "无效性别", not valid, "应拒绝非允许值")
    
    valid, msg = validate_gender("")
    log_test("验证器", "空性别", not valid, "应拒绝空值")
    
    print("\n--- 出生年月验证 ---")
    valid, msg = validate_birth_date("2006-05")
    log_test("验证器", "有效出生年月", valid, msg)
    
    valid, msg = validate_birth_date("")
    log_test("验证器", "空出生年月", not valid, "应拒绝空值")
    
    valid, msg = validate_birth_date("2006-5")
    log_test("验证器", "月份格式错误", not valid, "应拒绝单数字月份")
    
    valid, msg = validate_birth_date("2006/05")
    log_test("验证器", "分隔符错误", not valid, "应拒绝错误分隔符")
    
    valid, msg = validate_birth_date("2006-13")
    log_test("验证器", "无效月份", not valid, "应拒绝13月")
    
    valid, msg = validate_birth_date("1949-01")
    log_test("验证器", "年份过早", not valid, "应拒绝1950前年份")
    
    current_year = datetime.now().year + 1
    valid, msg = validate_birth_date(f"{current_year + 1}-01")
    log_test("验证器", "未来年份", not valid, "应拒绝未来年份")
    
    print("\n--- 班级验证 ---")
    valid, msg = validate_class_name("高一(3)班")
    log_test("验证器", "有效班级(半角括号)", valid, msg)
    
    valid, msg = validate_class_name("高二（5）班")
    log_test("验证器", "有效班级(全角括号)", valid, msg)
    
    valid, msg = validate_class_name("")
    log_test("验证器", "空班级", not valid, "应拒绝空值")
    
    valid, msg = validate_class_name("高一3班")
    log_test("验证器", "缺少括号", not valid, "应拒绝无括号格式")
    
    print("\n--- 入学年份验证 ---")
    valid, msg = validate_enrollment_year("2024")
    log_test("验证器", "有效入学年份", valid, msg)
    
    valid, msg = validate_enrollment_year("")
    log_test("验证器", "空入学年份", not valid, "应拒绝空值")
    
    valid, msg = validate_enrollment_year("24")
    log_test("验证器", "年份位数不足", not valid, "应拒绝非4位")
    
    valid, msg = validate_enrollment_year("1999")
    log_test("验证器", "年份过早", not valid, "应拒绝2000前年份")
    
    current_year = datetime.now().year
    valid, msg = validate_enrollment_year(str(current_year + 2))
    log_test("验证器", "年份过晚", not valid, "应拒绝过晚年份")


def test_student_validator():
    print("\n" + "=" * 60)
    print("【StudentValidator 综合验证测试】")
    print("=" * 60)
    
    existing_ids = {"20240001", "20240002"}
    
    print("\n--- 正常数据验证 ---")
    valid, msg = StudentValidator.validate_all(
        "20240003", "李四", "男", "2006-03", "高一(2)班", "2024",
        existing_ids=existing_ids
    )
    log_test("综合验证", "有效学生数据", valid, msg)
    
    print("\n--- 学号重复验证 ---")
    valid, msg = StudentValidator.validate_all(
        "20240001", "王五", "男", "2006-04", "高一(1)班", "2024",
        existing_ids=existing_ids
    )
    log_test("综合验证", "学号重复检测", not valid, "应拒绝重复学号")
    
    print("\n--- 多字段错误验证 ---")
    valid, msg = StudentValidator.validate_all(
        "", "", "未知", "2006-13", "无效班级", "99",
        existing_ids=existing_ids
    )
    log_test("综合验证", "多字段错误", not valid, f"应检测到错误: {msg}")
    
    print("\n--- 单字段验证 ---")
    valid, msg = StudentValidator.validate_field("student_id", "20240005")
    log_test("单字段验证", "学号字段", valid, msg)
    
    valid, msg = StudentValidator.validate_field("invalid_field", "value")
    log_test("单字段验证", "无效字段名", not valid, "应拒绝未知字段")


def test_data_manager():
    print("\n" + "=" * 60)
    print("【DataManager 数据管理测试】")
    print("=" * 60)
    
    setup_test_env()
    dm = DataManager()
    
    print("\n--- 添加学生测试 ---")
    student1 = Student("20240010", "测试学生A", "男", "2006-01", "高一(1)班", "2024")
    success, msg = dm.add_student(student1)
    log_test("添加学生", "添加新学生", success, msg)
    
    success, msg = dm.add_student(student1)
    log_test("添加学生", "重复添加检测", not success, "应拒绝重复学号")
    
    student2 = Student("20240011", "测试学生B", "女", "2006-02", "高一(2)班", "2024")
    success, msg = dm.add_student(student2)
    log_test("添加学生", "添加第二个学生", success, msg)
    
    print("\n--- 查询学生测试 ---")
    found = dm.get_student("20240010")
    log_test("查询学生", "按学号查询存在学生", found is not None, 
             f"找到: {found.name}" if found else "未找到")
    
    found = dm.get_student("99999999")
    log_test("查询学生", "按学号查询不存在学生", found is None, "应返回None")
    
    print("\n--- 搜索学生测试 ---")
    results = dm.search_students(name="测试")
    log_test("搜索学生", "按姓名模糊搜索", len(results) == 2, f"找到{len(results)}条记录")
    
    results = dm.search_students(class_name="高一(1)班")
    log_test("搜索学生", "按班级搜索", len(results) == 1, f"找到{len(results)}条记录")
    
    results = dm.search_students(student_id="2024001")
    log_test("搜索学生", "按学号前缀搜索", len(results) == 2, f"找到{len(results)}条记录")
    
    print("\n--- 修改学生测试 ---")
    success, msg = dm.update_student("20240010", {"name": "修改后姓名"})
    log_test("修改学生", "修改存在学生", success, msg)
    
    updated = dm.get_student("20240010")
    log_test("修改学生", "验证修改结果", updated.name == "修改后姓名", 
             f"新姓名: {updated.name}")
    
    success, msg = dm.update_student("99999999", {"name": "测试"})
    log_test("修改学生", "修改不存在学生", not success, "应拒绝修改不存在学号")
    
    print("\n--- 删除学生测试 ---")
    success, msg = dm.delete_student("20240011")
    log_test("删除学生", "删除存在学生", success, msg)
    
    found = dm.get_student("20240011")
    log_test("删除学生", "验证删除结果", found is None, "删除后应查不到")
    
    success, msg = dm.delete_student("99999999")
    log_test("删除学生", "删除不存在学生", not success, "应拒绝删除不存在学号")
    
    print("\n--- 统计功能测试 ---")
    dm2 = DataManager()
    dm2.add_student(Student("20240020", "学生A", "男", "2006-01", "高一(1)班", "2024"))
    dm2.add_student(Student("20240021", "学生B", "女", "2006-02", "高一(1)班", "2024"))
    dm2.add_student(Student("20240022", "学生C", "男", "2006-03", "高一(2)班", "2024"))
    dm2.add_student(Student("20230023", "学生D", "女", "2005-04", "高二(1)班", "2023"))
    
    stats = dm2.get_statistics()
    log_test("统计功能", "总人数统计", stats['total'] == 4, f"总数: {stats['total']}")
    log_test("统计功能", "班级统计", len(stats['by_class']) == 3, 
             f"班级数: {len(stats['by_class'])}")
    log_test("统计功能", "性别统计", '男' in stats['by_gender'] and '女' in stats['by_gender'], 
             f"性别分布: {stats['by_gender']}")
    
    print("\n--- 排序功能测试 ---")
    students = dm2.get_all_students(sort_by='enrollment_year')
    log_test("排序功能", "按入学年份排序", len(students) > 0, "排序成功")
    
    students = dm2.get_all_students(sort_by='class_name')
    log_test("排序功能", "按班级排序", len(students) > 0, "排序成功")


def test_boundary_conditions():
    print("\n" + "=" * 60)
    print("【边界条件测试】")
    print("=" * 60)
    
    setup_test_env()
    dm = DataManager()
    
    print("\n--- 空值/非法字符测试 ---")
    student = Student("", "", "", "", "", "")
    valid, msg = StudentValidator.validate_all(
        student.student_id, student.name, student.gender,
        student.birth_date, student.class_name, student.enrollment_year,
        existing_ids=dm.get_existing_ids()
    )
    log_test("边界测试", "全空值数据", not valid, f"应拒绝: {msg}")
    
    print("\n--- 特殊字符测试 ---")
    valid, msg = validate_name("张三<script>")
    log_test("边界测试", "姓名含HTML标签", valid, "当前未过滤特殊字符")
    
    valid, msg = validate_name("张三'; DROP TABLE--")
    log_test("边界测试", "姓名含SQL注入", valid, "当前未过滤SQL字符")
    
    print("\n--- 数据文件损坏测试 ---")
    corrupt_file = os.path.join(TEST_DATA_DIR, 'students.json')
    with open(corrupt_file, 'w', encoding='utf-8') as f:
        f.write("{ invalid json content")
    
    try:
        dm2 = DataManager()
        log_test("边界测试", "损坏JSON文件处理", True, "程序未崩溃")
    except Exception as e:
        log_test("边界测试", "损坏JSON文件处理", False, f"异常: {e}")
    
    print("\n--- 空数据文件测试 ---")
    with open(corrupt_file, 'w', encoding='utf-8') as f:
        f.write("")
    
    try:
        dm3 = DataManager()
        log_test("边界测试", "空文件处理", True, "程序未崩溃")
    except Exception as e:
        log_test("边界测试", "空文件处理", False, f"异常: {e}")
    
    print("\n--- 边界值测试 ---")
    valid, msg = validate_birth_date("1950-01")
    log_test("边界测试", "出生年份边界(1950)", valid, msg)
    
    current_year = datetime.now().year
    valid, msg = validate_birth_date(f"{current_year}-12")
    log_test("边界测试", "出生年份边界(当前年)", valid, msg)
    
    valid, msg = validate_enrollment_year("2000")
    log_test("边界测试", "入学年份边界(2000)", valid, msg)
    
    valid, msg = validate_enrollment_year(str(current_year + 1))
    log_test("边界测试", "入学年份边界(明年)", valid, msg)


def test_student_class():
    print("\n" + "=" * 60)
    print("【Student 类测试】")
    print("=" * 60)
    
    print("\n--- 对象创建与转换 ---")
    student = Student("20240001", "张三", "男", "2006-05", "高一(3)班", "2024")
    log_test("Student类", "对象创建", student.student_id == "20240001", "创建成功")
    
    d = student.to_dict()
    log_test("Student类", "to_dict转换", 
             d['student_id'] == "20240001" and d['name'] == "张三", 
             "字典转换正确")
    
    student2 = Student.from_dict(d)
    log_test("Student类", "from_dict创建", 
             student2.student_id == student.student_id, 
             "从字典创建成功")
    
    print("\n--- 字符串表示 ---")
    s = str(student)
    log_test("Student类", "__str__方法", "张三" in s and "20240001" in s, 
             f"输出: {s[:50]}...")


def print_summary():
    print("\n" + "=" * 60)
    print("【测试报告总结】")
    print("=" * 60)
    total = test_results['passed'] + test_results['failed']
    pass_rate = (test_results['passed'] / total * 100) if total > 0 else 0
    
    print(f"\n总测试数: {total}")
    print(f"通过: {test_results['passed']}")
    print(f"失败: {test_results['failed']}")
    print(f"通过率: {pass_rate:.1f}%")
    
    if test_results['errors']:
        print("\n【失败的测试详情】")
        for error in test_results['errors']:
            print(f"  {error}")


def main():
    print("=" * 60)
    print("    学生信息管理系统 - 综合测试")
    print("    测试时间:", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    print("=" * 60)
    
    test_validators()
    test_student_validator()
    test_student_class()
    test_data_manager()
    test_boundary_conditions()
    
    print_summary()


if __name__ == "__main__":
    main()
