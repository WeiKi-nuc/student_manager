"""
学生信息管理系统 - FastAPI REST API
"""
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from data_manager import DataManager
from core_student import Student, StudentValidator

app = FastAPI(
    title="学生信息管理系统 API",
    description="提供学生信息的增删改查和统计功能",
    version="1.0.0"
)

# 数据管理器实例
dm = DataManager()


class StudentCreate(BaseModel):
    """创建学生请求模型"""
    student_id: str = Field(..., description="学号，8位数字", min_length=8, max_length=8)
    name: str = Field(..., description="姓名", max_length=20)
    gender: str = Field(..., description="性别：男/女/其他")
    birth_date: str = Field(..., description="出生年月，格式 YYYY-MM")
    class_name: str = Field(..., description="班级，如：高一(3)班")
    enrollment_year: str = Field(..., description="入学年份，格式 YYYY")


class StudentUpdate(BaseModel):
    """更新学生请求模型"""
    name: Optional[str] = Field(None, description="姓名", max_length=20)
    gender: Optional[str] = Field(None, description="性别：男/女/其他")
    birth_date: Optional[str] = Field(None, description="出生年月，格式 YYYY-MM")
    class_name: Optional[str] = Field(None, description="班级，如：高一(3)班")
    enrollment_year: Optional[str] = Field(None, description="入学年份，格式 YYYY")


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


class ApiResponse(BaseModel):
    """通用API响应"""
    success: bool
    message: str
    data: Optional[Any] = None


@app.post("/students", response_model=ApiResponse, status_code=201)
def create_student(student: StudentCreate):
    """添加学生"""
    # 验证所有字段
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
    
    # 添加到数据管理器
    success, result = dm.add_student(new_student)
    
    if not success:
        raise HTTPException(status_code=400, detail=result)
    
    return ApiResponse(
        success=True,
        message=result,
        data=new_student.to_dict()
    )


@app.get("/students", response_model=ApiResponse)
def list_students(
    class_name: Optional[str] = Query(None, description="按班级过滤"),
    sort_by: Optional[str] = Query(None, description="排序字段：enrollment_year, class_name")
):
    """获取学生列表"""
    students = dm.get_all_students(sort_by=sort_by)
    
    # 按班级过滤
    if class_name:
        students = [s for s in students if class_name in s.class_name]
    
    return ApiResponse(
        success=True,
        message=f"共 {len(students)} 名学生",
        data=[s.to_dict() for s in students]
    )


@app.get("/students/{student_id}", response_model=ApiResponse)
def get_student(student_id: str):
    """获取单个学生"""
    student = dm.get_student(student_id)
    
    if not student:
        raise HTTPException(status_code=404, detail=f"学号 {student_id} 不存在")
    
    return ApiResponse(
        success=True,
        message="查询成功",
        data=student.to_dict()
    )


@app.put("/students/{student_id}", response_model=ApiResponse)
def update_student(student_id: str, updates: StudentUpdate):
    """更新学生信息"""
    # 检查学生是否存在
    student = dm.get_student(student_id)
    if not student:
        raise HTTPException(status_code=404, detail=f"学号 {student_id} 不存在")
    
    # 构建更新字段
    update_dict = {}
    for field in ['name', 'gender', 'birth_date', 'class_name', 'enrollment_year']:
        value = getattr(updates, field)
        if value is not None:
            # 验证字段
            valid, msg = StudentValidator.validate_field(field, value)
            if not valid:
                raise HTTPException(status_code=400, detail=f"{field} 校验失败: {msg}")
            update_dict[field] = value
    
    if not update_dict:
        raise HTTPException(status_code=400, detail="没有提供要更新的字段")
    
    # 执行更新
    success, result = dm.update_student(student_id, update_dict)
    
    if not success:
        raise HTTPException(status_code=400, detail=result)
    
    # 返回更新后的学生信息
    updated_student = dm.get_student(student_id)
    return ApiResponse(
        success=True,
        message=result,
        data=updated_student.to_dict()
    )


@app.delete("/students/{student_id}", response_model=ApiResponse)
def delete_student(student_id: str):
    """删除学生"""
    # 检查学生是否存在
    student = dm.get_student(student_id)
    if not student:
        raise HTTPException(status_code=404, detail=f"学号 {student_id} 不存在")
    
    # 执行删除
    success, result = dm.delete_student(student_id)
    
    if not success:
        raise HTTPException(status_code=400, detail=result)
    
    return ApiResponse(
        success=True,
        message=result
    )


@app.get("/statistics", response_model=ApiResponse)
def get_statistics():
    """获取统计信息"""
    stats = dm.get_statistics()
    
    return ApiResponse(
        success=True,
        message="统计信息获取成功",
        data=stats
    )


@app.get("/search", response_model=ApiResponse)
def search_students(
    student_id: Optional[str] = Query(None, description="学号"),
    name: Optional[str] = Query(None, description="姓名（支持模糊查询）"),
    class_name: Optional[str] = Query(None, description="班级（支持模糊查询）")
):
    """搜索学生"""
    if not any([student_id, name, class_name]):
        raise HTTPException(status_code=400, detail="请至少提供一个查询条件")
    
    results = dm.search_students(
        student_id=student_id,
        name=name,
        class_name=class_name
    )
    
    return ApiResponse(
        success=True,
        message=f"找到 {len(results)} 条记录",
        data=[s.to_dict() for s in results]
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
