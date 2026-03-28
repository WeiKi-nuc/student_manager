"""
学生信息管理系统 REST API
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any

from data_manager import DataManager
from core_student import Student, StudentValidator

app = FastAPI(title="学生信息管理系统 API", version="1.0.0")
dm = DataManager()


class StudentCreate(BaseModel):
    """创建学生请求模型"""
    student_id: str = Field(..., description="学号，8位数字", example="20240003")
    name: str = Field(..., description="姓名，非空", example="王五")
    gender: str = Field(..., description="性别，允许值: 男/女/其他", example="男")
    birth_date: str = Field(..., description="出生年月，格式: YYYY-MM", example="2006-03")
    class_name: str = Field(..., description="班级名称，如: 高一(3)班", example="高一(1)班")
    enrollment_year: str = Field(..., description="入学年份，格式: YYYY", example="2024")


class StudentUpdate(BaseModel):
    """更新学生请求模型"""
    name: Optional[str] = Field(None, description="姓名", example="王五")
    gender: Optional[str] = Field(None, description="性别", example="女")
    birth_date: Optional[str] = Field(None, description="出生年月", example="2006-03")
    class_name: Optional[str] = Field(None, description="班级名称", example="高一(2)班")
    enrollment_year: Optional[str] = Field(None, description="入学年份", example="2024")


class StudentResponse(BaseModel):
    """学生响应模型"""
    student_id: str
    name: str
    gender: str
    birth_date: str
    class_name: str
    enrollment_year: str

    class Config:
        from_attributes = True


@app.post("/students", status_code=201, response_model=dict, summary="添加学生")
def create_student(student: StudentCreate):
    """
    添加新学生
    - **student_id**: 学号，必须是8位数字
    - **name**: 姓名，不能为空
    - **gender**: 性别，只能是 '男', '女', '其他'
    - **birth_date**: 出生年月，格式 YYYY-MM
    - **class_name**: 班级名称，如 高一(3)班
    - **enrollment_year**: 入学年份，格式 YYYY
    """
    # 数据校验
    valid, msg = StudentValidator.validate_all(
        student.student_id,
        student.name,
        student.gender,
        student.birth_date,
        student.class_name,
        student.enrollment_year,
        dm.get_existing_ids()
    )
    
    if not valid:
        raise HTTPException(status_code=400, detail=msg)
    
    # 创建学生对象
    new_student = Student(
        student_id=student.student_id,
        name=student.name,
        gender=student.gender,
        birth_date=student.birth_date,
        class_name=student.class_name,
        enrollment_year=student.enrollment_year
    )
    
    success, result = dm.add_student(new_student)
    if not success:
        raise HTTPException(status_code=400, detail=result)
    
    return {
        "success": True,
        "message": result,
        "data": new_student.to_dict()
    }


@app.get("/students", response_model=dict, summary="获取学生列表")
def list_students(
    class_name: Optional[str] = Query(None, description="按班级筛选，如 高一(3)班"),
    sort_by: Optional[str] = Query(None, description="排序方式: student_id, name, class_name, enrollment_year")
):
    """
    获取学生列表，支持按班级筛选和排序
    """
    students = dm.get_all_students(sort_by=sort_by)
    
    # 按班级筛选
    if class_name:
        students = [s for s in students if s.class_name == class_name]
    
    return {
        "success": True,
        "count": len(students),
        "data": [s.to_dict() for s in students]
    }


@app.get("/students/{student_id}", response_model=dict, summary="获取单个学生信息")
def get_student(student_id: str):
    """
    根据学号获取单个学生信息
    - **student_id**: 学号
    """
    student = dm.get_student(student_id)
    if not student:
        raise HTTPException(status_code=404, detail=f"学号 {student_id} 不存在")
    
    return {
        "success": True,
        "data": student.to_dict()
    }


@app.put("/students/{student_id}", response_model=dict, summary="更新学生信息")
def update_student(student_id: str, updates: StudentUpdate):
    """
    更新学生信息，支持部分更新
    - **student_id**: 要更新的学生学号
    - **updates**: 需要更新的字段
    """
    # 检查学生是否存在
    student = dm.get_student(student_id)
    if not student:
        raise HTTPException(status_code=404, detail=f"学号 {student_id} 不存在")
    
    # 校验更新字段
    update_dict = {}
    errors = []
    
    if updates.name is not None:
        valid, msg = StudentValidator.validate_field('name', updates.name)
        if valid:
            update_dict['name'] = updates.name
        else:
            errors.append(f"姓名: {msg}")
    
    if updates.gender is not None:
        valid, msg = StudentValidator.validate_field('gender', updates.gender)
        if valid:
            update_dict['gender'] = updates.gender
        else:
            errors.append(f"性别: {msg}")
    
    if updates.birth_date is not None:
        valid, msg = StudentValidator.validate_field('birth_date', updates.birth_date)
        if valid:
            update_dict['birth_date'] = updates.birth_date
        else:
            errors.append(f"出生年月: {msg}")
    
    if updates.class_name is not None:
        valid, msg = StudentValidator.validate_field('class_name', updates.class_name)
        if valid:
            update_dict['class_name'] = updates.class_name
        else:
            errors.append(f"班级: {msg}")
    
    if updates.enrollment_year is not None:
        valid, msg = StudentValidator.validate_field('enrollment_year', updates.enrollment_year)
        if valid:
            update_dict['enrollment_year'] = updates.enrollment_year
        else:
            errors.append(f"入学年份: {msg}")
    
    if errors:
        raise HTTPException(status_code=400, detail="字段校验错误: " + "; ".join(errors))
    
    if not update_dict:
        raise HTTPException(status_code=400, detail="没有有效的更新字段")
    
    # 执行更新
    success, result = dm.update_student(student_id, update_dict)
    if not success:
        raise HTTPException(status_code=400, detail=result)
    
    # 返回更新后的数据
    updated_student = dm.get_student(student_id)
    return {
        "success": True,
        "message": result,
        "data": updated_student.to_dict()
    }


@app.delete("/students/{student_id}", response_model=dict, summary="删除学生")
def delete_student(student_id: str):
    """
    根据学号删除学生
    - **student_id**: 要删除的学生学号
    """
    student = dm.get_student(student_id)
    if not student:
        raise HTTPException(status_code=404, detail=f"学号 {student_id} 不存在")
    
    success, result = dm.delete_student(student_id)
    if not success:
        raise HTTPException(status_code=400, detail=result)
    
    return {
        "success": True,
        "message": result,
        "deleted_data": student.to_dict()
    }


@app.get("/statistics", response_model=dict, summary="获取统计信息")
def get_statistics():
    """
    获取学生统计信息，包括:
    - 总人数
    - 按入学年份分布
    - 按班级分布
    - 按性别分布
    """
    stats = dm.get_statistics()
    return {
        "success": True,
        "data": stats
    }


@app.get("/", response_model=dict, summary="API 根路径")
def root():
    return {
        "message": "欢迎使用学生信息管理系统 API",
        "version": "1.0.0",
        "docs_url": "/docs",
        "redoc_url": "/redoc"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("api:app", host="0.0.0.0", port=8000, reload=True)