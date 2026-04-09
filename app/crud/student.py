from sqlalchemy.orm import Session
from sqlalchemy import or_, func
from fastapi import HTTPException, status

from app.models.student import Student
from app.schemas.student import StudentCreate, StudentUpdate
from app.core.security import hash_password


# ──────────────────────────────────────────────
# CREATE
# ──────────────────────────────────────────────
def create_student(db: Session, student_data: StudentCreate) -> Student:
    """Create a new student record after checking for duplicate email."""
    existing = db.query(Student).filter(Student.email == student_data.email).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"A student with email '{student_data.email}' already exists."
        )

    hashed_pw = hash_password(student_data.password)

    new_student = Student(
        name=student_data.name,
        email=student_data.email,
        phone=student_data.phone,
        password=hashed_pw,
    )
    db.add(new_student)
    db.commit()
    db.refresh(new_student)
    return new_student


# ──────────────────────────────────────────────
# READ - ALL (with pagination and search)
# ──────────────────────────────────────────────
def get_all_students(
    db: Session,
    page: int = 1,
    page_size: int = 10,
    search: str = None,
) -> dict:
    """
    Retrieve all students with optional search by name or email,
    and pagination support.
    """
    query = db.query(Student)

    if search:
        search_term = f"%{search.lower()}%"
        query = query.filter(
            or_(
                func.lower(Student.name).like(search_term),
                func.lower(Student.email).like(search_term),
            )
        )

    total = query.count()
    offset = (page - 1) * page_size
    students = query.offset(offset).limit(page_size).all()

    return {
        "total": total,
        "page": page,
        "page_size": page_size,
        "students": students,
    }


# ──────────────────────────────────────────────
# READ - SINGLE
# ──────────────────────────────────────────────
def get_student_by_id(db: Session, student_id: int) -> Student:
    """Retrieve a single student by ID. Raises 404 if not found."""
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Student with id={student_id} not found."
        )
    return student


# ──────────────────────────────────────────────
# UPDATE
# ──────────────────────────────────────────────
def update_student(db: Session, student_id: int, update_data: StudentUpdate) -> Student:
    """Update student fields. Only provided (non-None) fields are updated."""
    student = get_student_by_id(db, student_id)

    update_fields = update_data.model_dump(exclude_unset=True)

    # If email is being updated, check for uniqueness
    if "email" in update_fields:
        conflict = (
            db.query(Student)
            .filter(Student.email == update_fields["email"], Student.id != student_id)
            .first()
        )
        if conflict:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Email '{update_fields['email']}' is already in use by another student."
            )

    # Hash new password if provided
    if "password" in update_fields:
        update_fields["password"] = hash_password(update_fields["password"])

    for field, value in update_fields.items():
        setattr(student, field, value)

    db.commit()
    db.refresh(student)
    return student


# ──────────────────────────────────────────────
# DELETE
# ──────────────────────────────────────────────
def delete_student(db: Session, student_id: int) -> dict:
    """Delete a student by ID. Raises 404 if not found."""
    student = get_student_by_id(db, student_id)
    db.delete(student)
    db.commit()
    return {"message": f"Student with id={student_id} has been deleted successfully."}
