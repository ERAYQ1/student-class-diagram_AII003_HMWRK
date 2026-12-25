"""Simple REST API using HTTP methods for the Student Class Implementation."""

from __future__ import annotations

from typing import Any

from flask import Flask, jsonify, request

from course import Course
from department import Department
from student import Student

app = Flask(__name__)

# In-memory data stores
departments: dict[str, Department] = {}
courses: dict[str, Course] = {}
students: dict[str, Student] = {}


def seed_data() -> None:
    """Reset and populate in-memory stores with initial sample data."""
    departments.clear()
    courses.clear()
    students.clear()

    com_dept = Department("COM", "Computer Engineering - Near East University")
    departments[com_dept.department_id] = com_dept

    ict_course = Course("AII003", "Information and Communication Technologies", 3)
    oop_course = Course("AII409", "Object-Oriented Programming II", 4)
    cyber_course = Course("AII435", "Cybersecurity", 3)

    for course in (ict_course, oop_course, cyber_course):
        com_dept.add_course(course)
        courses[course.course_code] = course

    student = Student(
        student_id="20231882",
        name="Eray Okuslug",
        email="20231882@std.neu.edu.tr",
        gpa=3.50,
        department=com_dept,
    )
    student.enroll_in_course(ict_course)
    student.enroll_in_course(oop_course)
    students[student.student_id] = student


def serialize_department(dept: Department) -> dict[str, Any]:
    """Convert a Department instance to a JSON-serializable dictionary."""
    return {
        "department_id": dept.department_id,
        "department_name": dept.department_name,
        "courses": [
            {"course_code": c.course_code, "course_name": c.course_name, "credits": c.credits}
            for c in dept.courses
        ],
    }


def serialize_course(course: Course) -> dict[str, Any]:
    """Convert a Course instance to a JSON-serializable dictionary."""
    return {
        "course_code": course.course_code,
        "course_name": course.course_name,
        "credits": course.credits,
        "enrolled_students": [
            {"student_id": s.student_id, "name": s.name}
            for s in course.enrolled_students
        ],
    }


def serialize_student(student: Student) -> dict[str, Any]:
    """Convert a Student instance to a JSON-serializable dictionary."""
    return {
        "student_id": student.student_id,
        "name": student.name,
        "email": student.email,
        "gpa": round(student.gpa, 2),
        "department": {
            "department_id": student.department.department_id,
            "department_name": student.department.department_name,
        },
        "enrolled_courses": [
            {"course_code": c.course_code, "course_name": c.course_name, "credits": c.credits}
            for c in student.enrolled_courses
        ],
    }


def _parse_json_body() -> tuple[dict[str, Any] | None, Any]:
    """Parse JSON request body and return (data, error_response)."""
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return None, (jsonify({"error": "Request body must be a valid JSON object."}), 400)
    return data, None


# ---------------------------------------------------------------------------
# Index / Health
# ---------------------------------------------------------------------------
@app.route("/", methods=["GET"])
def index():
    """Return API metadata and available endpoints."""
    return jsonify(
        {
            "message": "Student Management REST API (AII003)",
            "endpoints": {
                "students": "/students",
                "student_detail": "/students/<student_id>",
                "student_courses": "/students/<student_id>/courses",
                "student_enrollment": "/students/<student_id>/courses/<course_code>",
                "departments": "/departments",
                "courses": "/courses",
            },
        }
    ), 200


# ---------------------------------------------------------------------------
# Student Endpoints (GET, POST, PUT, PATCH, DELETE)
# ---------------------------------------------------------------------------
@app.route("/students", methods=["GET"])
def get_students():
    """Retrieve all students, optionally filtered by department_id."""
    dept_filter = request.args.get("department_id")
    result = list(students.values())
    if dept_filter:
        result = [s for s in result if s.department.department_id == dept_filter]
    return jsonify([serialize_student(s) for s in result]), 200


@app.route("/students/<student_id>", methods=["GET"])
def get_student(student_id: str):
    """Retrieve a single student by student_id."""
    student = students.get(student_id)
    if student is None:
        return jsonify({"error": f"Student '{student_id}' not found."}), 404
    return jsonify(serialize_student(student)), 200


@app.route("/students", methods=["POST"])
def create_student():
    """Create a new student."""
    data, err = _parse_json_body()
    if err:
        return err

    required_fields = ("student_id", "name", "email", "gpa", "department_id")
    missing = [f for f in required_fields if f not in data]
    if missing:
        return jsonify({"error": f"Missing required fields: {', '.join(missing)}"}), 400

    student_id = str(data["student_id"]).strip()
    if student_id in students:
        return jsonify({"error": f"Student '{student_id}' already exists."}), 409

    department = departments.get(str(data["department_id"]).strip())
    if department is None:
        return jsonify({"error": f"Department '{data['department_id']}' not found."}), 404

    try:
        student = Student(
            student_id=student_id,
            name=str(data["name"]),
            email=str(data["email"]),
            gpa=float(data["gpa"]),
            department=department,
        )
    except (ValueError, TypeError) as exc:
        return jsonify({"error": str(exc)}), 400

    students[student.student_id] = student
    return jsonify(serialize_student(student)), 201


@app.route("/students/<student_id>", methods=["PUT"])
def replace_student(student_id: str):
    """Replace all mutable fields of an existing student."""
    student = students.get(student_id)
    if student is None:
        return jsonify({"error": f"Student '{student_id}' not found."}), 404

    data, err = _parse_json_body()
    if err:
        return err

    required_fields = ("name", "email", "gpa", "department_id")
    missing = [f for f in required_fields if f not in data]
    if missing:
        return jsonify({"error": f"Missing required fields: {', '.join(missing)}"}), 400

    department = departments.get(str(data["department_id"]).strip())
    if department is None:
        return jsonify({"error": f"Department '{data['department_id']}' not found."}), 404

    # Validate before mutating to keep updates atomic
    try:
        new_name = str(data["name"])
        new_email = str(data["email"])
        new_gpa = float(data["gpa"])
        # Probe validation using a temporary Student instance
        Student(student_id, new_name, new_email, new_gpa, department)
    except (ValueError, TypeError) as exc:
        return jsonify({"error": str(exc)}), 400

    student.name = new_name
    student.email = new_email
    student.update_gpa(new_gpa)
    student.department = department
    return jsonify(serialize_student(student)), 200


@app.route("/students/<student_id>", methods=["PATCH"])
def update_student(student_id: str):
    """Partially update a student's fields (name, email, gpa, department_id)."""
    student = students.get(student_id)
    if student is None:
        return jsonify({"error": f"Student '{student_id}' not found."}), 404

    data, err = _parse_json_body()
    if err:
        return err

    updatable = {"name", "email", "gpa", "department_id"}
    if not any(field in data for field in updatable):
        return jsonify({"error": "Provide at least one field to update: name, email, gpa, department_id."}), 400

    new_department = student.department
    if "department_id" in data:
        dept = departments.get(str(data["department_id"]).strip())
        if dept is None:
            return jsonify({"error": f"Department '{data['department_id']}' not found."}), 404
        new_department = dept

    try:
        new_name = str(data["name"]) if "name" in data else student.name
        new_email = str(data["email"]) if "email" in data else student.email
        new_gpa = float(data["gpa"]) if "gpa" in data else student.gpa
        Student(student_id, new_name, new_email, new_gpa, new_department)
    except (ValueError, TypeError) as exc:
        return jsonify({"error": str(exc)}), 400

    if "name" in data:
        student.name = new_name
    if "email" in data:
        student.email = new_email
    if "gpa" in data:
        student.update_gpa(new_gpa)
    if "department_id" in data:
        student.department = new_department

    return jsonify(serialize_student(student)), 200


@app.route("/students/<student_id>", methods=["DELETE"])
def delete_student(student_id: str):
    """Delete a student and remove them from all enrolled courses."""
    student = students.pop(student_id, None)
    if student is None:
        return jsonify({"error": f"Student '{student_id}' not found."}), 404

    for course in student.enrolled_courses:
        student.drop_course(course)

    return jsonify({"message": f"Student '{student_id}' deleted successfully."}), 200


# ---------------------------------------------------------------------------
# Student Course Enrollment Endpoints
# ---------------------------------------------------------------------------
@app.route("/students/<student_id>/courses", methods=["GET"])
def get_student_courses(student_id: str):
    """List all courses a student is enrolled in."""
    student = students.get(student_id)
    if student is None:
        return jsonify({"error": f"Student '{student_id}' not found."}), 404
    return jsonify([serialize_course(c) for c in student.enrolled_courses]), 200


@app.route("/students/<student_id>/courses/<course_code>", methods=["POST"])
def enroll_student_in_course(student_id: str, course_code: str):
    """Enroll a student in a course."""
    student = students.get(student_id)
    if student is None:
        return jsonify({"error": f"Student '{student_id}' not found."}), 404

    course = courses.get(course_code)
    if course is None:
        return jsonify({"error": f"Course '{course_code}' not found."}), 404

    if not student.enroll_in_course(course):
        return jsonify({"error": f"Student '{student_id}' is already enrolled in '{course_code}'."}), 409

    return jsonify(serialize_student(student)), 200


@app.route("/students/<student_id>/courses/<course_code>", methods=["DELETE"])
def drop_student_course(student_id: str, course_code: str):
    """Drop a course for a student."""
    student = students.get(student_id)
    if student is None:
        return jsonify({"error": f"Student '{student_id}' not found."}), 404

    course = courses.get(course_code)
    if course is None:
        return jsonify({"error": f"Course '{course_code}' not found."}), 404

    if not student.drop_course(course):
        return jsonify({"error": f"Student '{student_id}' is not enrolled in '{course_code}'."}), 404

    return jsonify(serialize_student(student)), 200


# ---------------------------------------------------------------------------
# Department & Course Endpoints
# ---------------------------------------------------------------------------
@app.route("/departments", methods=["GET"])
def get_departments():
    """Retrieve all departments."""
    return jsonify([serialize_department(d) for d in departments.values()]), 200


@app.route("/departments/<department_id>", methods=["GET"])
def get_department(department_id: str):
    """Retrieve a single department by department_id."""
    dept = departments.get(department_id)
    if dept is None:
        return jsonify({"error": f"Department '{department_id}' not found."}), 404
    return jsonify(serialize_department(dept)), 200


@app.route("/departments", methods=["POST"])
def create_department():
    """Create a new department."""
    data, err = _parse_json_body()
    if err:
        return err

    if "department_id" not in data or "department_name" not in data:
        return jsonify({"error": "Missing required fields: department_id, department_name"}), 400

    dept_id = str(data["department_id"]).strip()
    if dept_id in departments:
        return jsonify({"error": f"Department '{dept_id}' already exists."}), 409

    try:
        dept = Department(dept_id, str(data["department_name"]))
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400

    departments[dept.department_id] = dept
    return jsonify(serialize_department(dept)), 201


@app.route("/courses", methods=["GET"])
def get_courses():
    """Retrieve all courses."""
    return jsonify([serialize_course(c) for c in courses.values()]), 200


@app.route("/courses/<course_code>", methods=["GET"])
def get_course(course_code: str):
    """Retrieve a single course by course_code."""
    course = courses.get(course_code)
    if course is None:
        return jsonify({"error": f"Course '{course_code}' not found."}), 404
    return jsonify(serialize_course(course)), 200


@app.route("/courses", methods=["POST"])
def create_course():
    """Create a new course and optionally attach it to a department."""
    data, err = _parse_json_body()
    if err:
        return err

    required_fields = ("course_code", "course_name", "credits")
    missing = [f for f in required_fields if f not in data]
    if missing:
        return jsonify({"error": f"Missing required fields: {', '.join(missing)}"}), 400

    code = str(data["course_code"]).strip()
    if code in courses:
        return jsonify({"error": f"Course '{code}' already exists."}), 409

    dept = None
    if "department_id" in data and data["department_id"] is not None:
        dept = departments.get(str(data["department_id"]).strip())
        if dept is None:
            return jsonify({"error": f"Department '{data['department_id']}' not found."}), 404

    try:
        course = Course(code, str(data["course_name"]), int(data["credits"]))
    except (ValueError, TypeError) as exc:
        return jsonify({"error": str(exc)}), 400

    courses[course.course_code] = course
    if dept is not None:
        dept.add_course(course)

    return jsonify(serialize_course(course)), 201


seed_data()

if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
