"""
学生信息管理系统 REST API
基于 FastAPI 实现
"""
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field
from typing import Optional, List
from data_manager import DataManager
from core_student import Student, StudentValidator

app = FastAPI(
    title="学生信息管理系统 API",
    description="提供学生信息的增删改查和统计功能",
    version="1.0.0"
)

dm = DataManager()


class StudentCreate(BaseModel):
    student_id: str = Field(..., description="学号(8位数字)", example="20240001")
    name: str = Field(..., description="姓名", example="张三")
    gender: str = Field(..., description="性别(男/女/其他)", example="男")
    birth_date: str = Field(..., description="出生年月(YYYY-MM)", example="2006-05")
    class_name: str = Field(..., description="班级", example="高一(3)班")
    enrollment_year: str = Field(..., description="入学年份(YYYY)", example="2024")


class StudentUpdate(BaseModel):
    name: Optional[str] = Field(None, description="姓名")
    gender: Optional[str] = Field(None, description="性别(男/女/其他)")
    birth_date: Optional[str] = Field(None, description="出生年月(YYYY-MM)")
    class_name: Optional[str] = Field(None, description="班级")
    enrollment_year: Optional[str] = Field(None, description="入学年份(YYYY)")


class StudentResponse(BaseModel):
    student_id: str
    name: str
    gender: str
    birth_date: str
    class_name: str
    enrollment_year: str


class StatisticsResponse(BaseModel):
    total: int
    by_year: dict
    by_class: dict
    by_gender: dict


class MessageResponse(BaseModel):
    success: bool
    message: str
    data: Optional[dict] = None


@app.post("/students", status_code=201, response_model=MessageResponse)
def create_student(student: StudentCreate):
    """添加学生"""
    valid, msg = StudentValidator.validate_all(
        student.student_id,
        student.name,
        student.gender,
        student.birth_date,
        student.class_name,
        student.enrollment_year,
        existing_ids=dm.get_existing_ids()
    )
    
    if not valid:
        raise HTTPException(status_code=400, detail=msg)
    
    new_student = Student(
        student.student_id,
        student.name,
        student.gender,
        student.birth_date,
        student.class_name,
        student.enrollment_year
    )
    
    success, result = dm.add_student(new_student)
    
    if not success:
        raise HTTPException(status_code=400, detail=result)
    
    return MessageResponse(
        success=True,
        message=result,
        data=new_student.to_dict()
    )


@app.get("/students", response_model=List[StudentResponse])
def list_students(
    class_name: Optional[str] = Query(None, description="按班级过滤"),
    name: Optional[str] = Query(None, description="按姓名模糊搜索"),
    student_id: Optional[str] = Query(None, description="按学号搜索"),
    sort_by: Optional[str] = Query(None, description="排序字段(student_id/name/class_name/enrollment_year)")
):
    """获取学生列表，支持过滤和排序"""
    if class_name or name or student_id:
        students = dm.search_students(
            student_id=student_id,
            name=name,
            class_name=class_name
        )
    else:
        students = dm.get_all_students(sort_by=sort_by)
    
    return [s.to_dict() for s in students]


@app.get("/students/{student_id}", response_model=StudentResponse)
def get_student(student_id: str):
    """获取单个学生信息"""
    student = dm.get_student(student_id)
    
    if not student:
        raise HTTPException(status_code=404, detail=f"学号 {student_id} 不存在")
    
    return student.to_dict()


@app.put("/students/{student_id}", response_model=MessageResponse)
def update_student(student_id: str, updates: StudentUpdate):
    """更新学生信息"""
    student = dm.get_student(student_id)
    
    if not student:
        raise HTTPException(status_code=404, detail=f"学号 {student_id} 不存在")
    
    update_data = {}
    for field, value in updates.model_dump(exclude_unset=True).items():
        if value is not None:
            valid, msg = StudentValidator.validate_field(field, value)
            if not valid:
                raise HTTPException(status_code=400, detail=f"{field}: {msg}")
            update_data[field] = value
    
    if not update_data:
        return MessageResponse(
            success=True,
            message="没有需要更新的字段",
            data=student.to_dict()
        )
    
    success, result = dm.update_student(student_id, update_data)
    
    if not success:
        raise HTTPException(status_code=400, detail=result)
    
    updated_student = dm.get_student(student_id)
    return MessageResponse(
        success=True,
        message=result,
        data=updated_student.to_dict()
    )


@app.delete("/students/{student_id}", response_model=MessageResponse)
def delete_student(student_id: str):
    """删除学生"""
    student = dm.get_student(student_id)
    
    if not student:
        raise HTTPException(status_code=404, detail=f"学号 {student_id} 不存在")
    
    success, result = dm.delete_student(student_id)
    
    if not success:
        raise HTTPException(status_code=400, detail=result)
    
    return MessageResponse(
        success=True,
        message=result
    )


@app.get("/statistics", response_model=StatisticsResponse)
def get_statistics():
    """获取统计信息"""
    stats = dm.get_statistics()
    return StatisticsResponse(**stats)


@app.get("/health")
def health_check():
    """健康检查"""
    return {"status": "healthy", "students_count": len(dm.students)}
