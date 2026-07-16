from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy.orm import Session
from database import SessionLocal
import models

app = FastAPI()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.get("/courses/{course_id}/students")
def get_students_in_course(course_id: int, db: Session = Depends(get_db)):

    course = db.query(models.Course).filter(
        models.Course.id == course_id).first()
    if course is None:
        raise HTTPException(status_code=404, detail="Khóa học không tồn tại")

    query = db.query(models.Student).join(
        models.Enrollment,
        models.Student.id == models.Enrollment.student_id
    ).filter(
        models.Enrollment.course_id == course_id
    ).filter(
        models.Enrollment.status != "CANCELLED"
    ).filter(
        models.Student.status == "ACTIVE"
    ).distinct().order_by(models.Student.full_name)

    students_list = query.all()

    output_students = []
    for s in students_list:
        output_students.append({
            "id": s.id,
            "full_name": s.full_name,
            "email": s.email
        })

    return {
        "course_id": course.id,
        "course_name": course.name,
        "total_students": len(output_students),
        "students": output_students
    }
