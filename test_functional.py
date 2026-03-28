"""
功能测试脚本
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from data_manager import DataManager
from core_student import Student, StudentValidator

def test_functional():
    """功能测试"""
    print("=" * 60)
    print("功能测试开始")
    print("=" * 60)
    
    dm = DataManager()
    
    # 测试1: 添加学生
    print("\n[测试1] 添加学生")
    student_data = {
        'student_id': '20240002',
        'name': '李四',
        'gender': '女',
        'birth_date': '2006-08',
        'class_name': '高一(2)班',
        'enrollment_year': '2024'
    }
    
    valid, msg = StudentValidator.validate_all(
        student_data['student_id'],
        student_data['name'],
        student_data['gender'],
        student_data['birth_date'],
        student_data['class_name'],
        student_data['enrollment_year'],
        dm.get_existing_ids()
    )
    print(f"  数据校验: {'通过' if valid else '失败'} - {msg}")
    
    if valid:
        student = Student(**student_data)
        success, result = dm.add_student(student)
        print(f"  添加结果: {'成功' if success else '失败'} - {result}")
    
    # 测试2: 查询学生
    print("\n[测试2] 查询学生")
    results = dm.search_students(name='张三')
    print(f"  按姓名查询 '张三': 找到 {len(results)} 条记录")
    for s in results:
        print(f"    - {s}")
    
    # 测试3: 列出所有学生
    print("\n[测试3] 列出所有学生")
    all_students = dm.get_all_students()
    print(f"  总学生数: {len(all_students)}")
    
    # 测试4: 按班级排序
    print("\n[测试4] 按班级排序")
    sorted_students = dm.get_all_students(sort_by='class_name')
    print("  排序结果:")
    for s in sorted_students:
        print(f"    - {s.class_name}: {s.name}")
    
    # 测试5: 修改学生信息
    print("\n[测试5] 修改学生信息")
    test_id = '20240001'
    updates = {'name': '张三丰', 'class_name': '高二(1)班'}
    success, result = dm.update_student(test_id, updates)
    print(f"  修改结果: {'成功' if success else '失败'} - {result}")
    if success:
        s = dm.get_student(test_id)
        print(f"  修改后信息: 姓名={s.name}, 班级={s.class_name}")
    
    # 测试6: 统计信息
    print("\n[测试6] 统计信息")
    stats = dm.get_statistics()
    print(f"  总人数: {stats['total']} 人")
    print(f"  按性别分布: {stats['by_gender']}")
    
    print("\n" + "=" * 60)
    print("功能测试完成")
    print("=" * 60)

def test_boundary():
    """边界测试"""
    print("\n" + "=" * 60)
    print("边界测试开始")
    print("=" * 60)
    
    dm = DataManager()
    
    # 测试1: 空值测试
    print("\n[边界测试1] 空值测试")
    valid, msg = StudentValidator.validate_all('', '', '', '', '', '')
    print(f"  全空输入: {'通过' if valid else '失败'} - {msg}")
    
    # 测试2: 学号格式错误
    print("\n[边界测试2] 学号格式错误")
    valid, msg = validate_student_id('12345')  # 5位
    print(f"  5位学号: {'通过' if valid else '失败'} - {msg}")
    
    valid, msg = validate_student_id('abc12345')  # 含字母
    print(f"  含字母学号: {'通过' if valid else '失败'} - {msg}")
    
    # 测试3: 学号重复添加
    print("\n[边界测试3] 学号重复添加")
    existing_ids = dm.get_existing_ids()
    if existing_ids:
        duplicate_id = list(existing_ids)[0]
        valid, msg = StudentValidator.validate_all(
            duplicate_id, '测试', '男', '2000-01', '高一(1)班', '2024',
            existing_ids
        )
        print(f"  重复学号 {duplicate_id}: {'通过' if valid else '失败'} - {msg}")
    
    # 测试4: 修改不存在的学号
    print("\n[边界测试4] 修改不存在的学号")
    success, result = dm.update_student('99999999', {'name': '测试'})
    print(f"  修改结果: {'成功' if success else '失败'} - {result}")
    
    # 测试5: 删除不存在的学号
    print("\n[边界测试5] 删除不存在的学号")
    success, result = dm.delete_student('99999999')
    print(f"  删除结果: {'成功' if success else '失败'} - {result}")
    
    # 测试6: 性别非法值
    print("\n[边界测试6] 性别非法值")
    valid, msg = validate_gender('未知')
    print(f"  性别='未知': {'通过' if valid else '失败'} - {msg}")
    
    # 测试7: 日期格式错误
    print("\n[边界测试7] 日期格式错误")
    valid, msg = validate_birth_date('2006/05')  # 错误分隔符
    print(f"  日期='2006/05': {'通过' if valid else '失败'} - {msg}")
    
    valid, msg = validate_birth_date('2006-13')  # 无效月份
    print(f"  日期='2006-13': {'通过' if valid else '失败'} - {msg}")
    
    print("\n" + "=" * 60)
    print("边界测试完成")
    print("=" * 60)

# 导入验证函数
from utils.validators import (
    validate_student_id,
    validate_name,
    validate_gender,
    validate_birth_date,
    validate_class_name,
    validate_enrollment_year
)

if __name__ == "__main__":
    test_functional()
    test_boundary()