# Student Class Diagram

An object-oriented Python project for **AII003** implementing a UML Student Class Diagram (`Department`, `Course`, and `Student`), complete with a CLI demo, a Flask REST API using HTTP methods (`GET`, `POST`, `PUT`, `PATCH`, `DELETE`), and a Tkinter desktop GUI.

**Author:** Eray Okuslug (20231882) — Near East University, Department of Computer Engineering

## Project Structure

- `department.py` – `Department` class
- `course.py` – `Course` class
- `student.py` – `Student` class
- `main.py` – Example CLI usage script
- `api.py` – Simple REST API using HTTP methods (`GET`, `POST`, `PUT`, `PATCH`, `DELETE`)
- `gui.py` – Desktop GUI built with Python `tkinter` for managing Students, Courses, and Departments
- `test_api.py` – Unit tests for the REST API endpoints
- `requirements.txt` – Python dependencies (`flask`)

## UML Class Diagram

```mermaid
classDiagram
    class Department {
        -str department_id
        -str department_name
        -list~Course~ courses
        +add_course(course: Course) bool
        +get_department_info() str
    }

    class Course {
        -str course_code
        -str course_name
        -int credits
        -list~Student~ enrolled_students
        +add_student(student: Student) bool
        +remove_student(student: Student) bool
        +get_course_info() str
    }

    class Student {
        -str student_id
        -str name
        -str email
        -float gpa
        -Department department
        -list~Course~ enrolled_courses
        +enroll_in_course(course: Course) bool
        +drop_course(course: Course) bool
        +update_gpa(new_gpa: float) None
        +get_student_info() str
    }

    Department "1" o-- "0..*" Course : offers
    Student "0..*" --> "1" Department : belongs to
    Student "0..*" -- "0..*" Course : enrolls in
```

## How to Run

### 1. Run the CLI Demo

```bash
python main.py
```

### 2. Run the REST API

Install dependencies and start the Flask server:

```bash
pip install -r requirements.txt
python api.py
```

The API runs at `http://127.0.0.1:5000`.

### 3. Run the Desktop GUI

```bash
python gui.py
```

The GUI uses Python's built-in `tkinter` library and provides three tabs:
- **Students**: Add/delete students, update GPA, enroll in or drop courses, and inspect `get_student_info()`.
- **Courses**: Add courses to departments and view synchronized student rosters via `get_course_info()`.
- **Departments**: Add departments and view offered courses via `get_department_info()`.

### 4. Run the API Tests

```bash
python -m unittest test_api.py -v
```

## API Endpoints

| HTTP Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/` | API overview and available endpoints |
| `GET` | `/students` | List all students (optional `?department_id=COM`) |
| `GET` | `/students/<student_id>` | Retrieve a student by ID |
| `POST` | `/students` | Create a new student |
| `PUT` | `/students/<student_id>` | Replace a student's details |
| `PATCH` | `/students/<student_id>` | Partially update a student (e.g. GPA, email, name) |
| `DELETE` | `/students/<student_id>` | Delete a student and remove from enrolled courses |
| `GET` | `/students/<student_id>/courses` | List courses a student is enrolled in |
| `POST` | `/students/<student_id>/courses/<course_code>` | Enroll a student in a course |
| `DELETE` | `/students/<student_id>/courses/<course_code>` | Drop a course for a student |
| `GET` | `/departments` | List all departments |
| `GET` | `/departments/<department_id>` | Retrieve a department by ID |
| `POST` | `/departments` | Create a new department |
| `GET` | `/courses` | List all courses |
| `GET` | `/courses/<course_code>` | Retrieve a course by code |
| `POST` | `/courses` | Create a new course |

### Example Requests (`curl`)

```bash
# GET all students
curl http://127.0.0.1:5000/students

# POST a new student
curl -X POST http://127.0.0.1:5000/students \
  -H "Content-Type: application/json" \
  -d '{"student_id":"20231999","name":"Ada Lovelace","email":"ada@std.neu.edu.tr","gpa":3.95,"department_id":"COM"}'

# PATCH update GPA
curl -X PATCH http://127.0.0.1:5000/students/20231882 \
  -H "Content-Type: application/json" \
  -d '{"gpa":3.75}'

# PUT replace student details
curl -X PUT http://127.0.0.1:5000/students/20231882 \
  -H "Content-Type: application/json" \
  -d '{"name":"Eray Okuslug","email":"20231882@std.neu.edu.tr","gpa":3.80,"department_id":"COM"}'

# POST enroll in a course
curl -X POST http://127.0.0.1:5000/students/20231882/courses/AII435

# DELETE drop a course
curl -X DELETE http://127.0.0.1:5000/students/20231882/courses/AII435

# DELETE a student
curl -X DELETE http://127.0.0.1:5000/students/20231999
```
