from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session
from typing import Optional

from app.database import get_db
from app.schemas.student import StudentCreate, StudentUpdate, StudentResponse, StudentListResponse
from app.crud import student as crud

router = APIRouter(
    prefix="/students",
    tags=["Students"],
)


# ──────────────────────────────────────────────
# POST /students — Create a new student
# ──────────────────────────────────────────────
@router.post(
    "/",
    response_model=StudentResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new student",
    description="Register a new student. Email must be unique. Password is hashed automatically.",
)
def create_student(
    student_data: StudentCreate,
    db: Session = Depends(get_db),
):
    return crud.create_student(db=db, student_data=student_data)


# ──────────────────────────────────────────────
# GET /students — Get all students (paginated + searchable)
# ──────────────────────────────────────────────
@router.get(
    "/",
    response_model=StudentListResponse,
    status_code=status.HTTP_200_OK,
    summary="Get all students",
    description="Returns a paginated list of students. Supports search by name or email.",
)
def get_students(
    page: int = Query(default=1, ge=1, description="Page number (starts at 1)"),
    page_size: int = Query(default=10, ge=1, le=100, description="Number of students per page"),
    search: Optional[str] = Query(default=None, description="Search by name or email"),
    db: Session = Depends(get_db),
):
    return crud.get_all_students(db=db, page=page, page_size=page_size, search=search)


# ──────────────────────────────────────────────
# GET /students/{id} — Get a single student by ID
# ──────────────────────────────────────────────
@router.get(
    "/{student_id}",
    response_model=StudentResponse,
    status_code=status.HTTP_200_OK,
    summary="Get a student by ID",
    description="Retrieve a single student's details by their unique ID.",
)
def get_student(
    student_id: int,
    db: Session = Depends(get_db),
):
    return crud.get_student_by_id(db=db, student_id=student_id)


# ──────────────────────────────────────────────
# PATCH /students/{id} — Partially update a student
# ──────────────────────────────────────────────
@router.patch(
    "/{student_id}",
    response_model=StudentResponse,
    status_code=status.HTTP_200_OK,
    summary="Update a student (partial)",
    description="Update one or more fields of an existing student. Only provided fields are updated.",
)
def update_student(
    student_id: int,
    update_data: StudentUpdate,
    db: Session = Depends(get_db),
):
    return crud.update_student(db=db, student_id=student_id, update_data=update_data)


# ──────────────────────────────────────────────
# DELETE /students/{id} — Delete a student
# ──────────────────────────────────────────────
@router.delete(
    "/{student_id}",
    status_code=status.HTTP_200_OK,
    summary="Delete a student",
    description="Permanently remove a student from the database by their ID.",
)
def delete_student(
    student_id: int,
    db: Session = Depends(get_db),
):
    return crud.delete_student(db=db, student_id=student_id)
