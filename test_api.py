"""Unit tests for the Student Management REST API."""

import unittest

import api


class StudentAPITestCase(unittest.TestCase):
    """Test CRUD and enrollment endpoints across HTTP methods."""

    def setUp(self) -> None:
        api.seed_data()
        api.app.config["TESTING"] = True
        self.client = api.app.test_client()

    def test_index(self) -> None:
        resp = self.client.get("/")
        self.assertEqual(resp.status_code, 200)
        self.assertIn("endpoints", resp.get_json())

    def test_get_students_and_single_student(self) -> None:
        resp = self.client.get("/students")
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertEqual(len(data), 1)
        self.assertEqual(data[0]["student_id"], "20231882")

        detail = self.client.get("/students/20231882")
        self.assertEqual(detail.status_code, 200)
        self.assertEqual(detail.get_json()["name"], "Eray Okuslug")

        missing = self.client.get("/students/99999999")
        self.assertEqual(missing.status_code, 404)

    def test_post_create_student(self) -> None:
        payload = {
            "student_id": "20231999",
            "name": "Ada Lovelace",
            "email": "ada@std.neu.edu.tr",
            "gpa": 3.95,
            "department_id": "COM",
        }
        resp = self.client.post("/students", json=payload)
        self.assertEqual(resp.status_code, 201)
        body = resp.get_json()
        self.assertEqual(body["student_id"], "20231999")
        self.assertEqual(body["gpa"], 3.95)

        # Duplicate should return 409 Conflict
        dup = self.client.post("/students", json=payload)
        self.assertEqual(dup.status_code, 409)

        # Invalid GPA should return 400 Bad Request
        bad = self.client.post(
            "/students",
            json={**payload, "student_id": "20232000", "gpa": 4.5},
        )
        self.assertEqual(bad.status_code, 400)

    def test_put_replace_student(self) -> None:
        resp = self.client.put(
            "/students/20231882",
            json={
                "name": "Eray Okuslug Updated",
                "email": "eray.updated@std.neu.edu.tr",
                "gpa": 3.85,
                "department_id": "COM",
            },
        )
        self.assertEqual(resp.status_code, 200)
        body = resp.get_json()
        self.assertEqual(body["name"], "Eray Okuslug Updated")
        self.assertEqual(body["gpa"], 3.85)

    def test_patch_update_student_gpa(self) -> None:
        resp = self.client.patch("/students/20231882", json={"gpa": 3.75})
        self.assertEqual(resp.status_code, 200)
        body = resp.get_json()
        self.assertEqual(body["gpa"], 3.75)
        self.assertEqual(body["name"], "Eray Okuslug")

    def test_enroll_and_drop_course(self) -> None:
        # Enroll in AII435
        enroll_resp = self.client.post("/students/20231882/courses/AII435")
        self.assertEqual(enroll_resp.status_code, 200)
        codes = [c["course_code"] for c in enroll_resp.get_json()["enrolled_courses"]]
        self.assertIn("AII435", codes)

        # Verify bidirectional sync on course endpoint
        course_resp = self.client.get("/courses/AII435")
        student_ids = [s["student_id"] for s in course_resp.get_json()["enrolled_students"]]
        self.assertIn("20231882", student_ids)

        # Drop AII435
        drop_resp = self.client.delete("/students/20231882/courses/AII435")
        self.assertEqual(drop_resp.status_code, 200)
        codes_after = [c["course_code"] for c in drop_resp.get_json()["enrolled_courses"]]
        self.assertNotIn("AII435", codes_after)

        # Verify student removed from course roster
        course_resp_after = self.client.get("/courses/AII435")
        student_ids_after = [s["student_id"] for s in course_resp_after.get_json()["enrolled_students"]]
        self.assertNotIn("20231882", student_ids_after)

    def test_delete_student(self) -> None:
        resp = self.client.delete("/students/20231882")
        self.assertEqual(resp.status_code, 200)

        # Student should no longer exist
        self.assertEqual(self.client.get("/students/20231882").status_code, 404)

        # Enrolled course roster should also be cleaned up
        course_resp = self.client.get("/courses/AII003")
        self.assertEqual(course_resp.get_json()["enrolled_students"], [])

    def test_departments_and_courses_endpoints(self) -> None:
        dept_resp = self.client.post(
            "/departments",
            json={"department_id": "SWE", "department_name": "Software Engineering"},
        )
        self.assertEqual(dept_resp.status_code, 201)

        course_resp = self.client.post(
            "/courses",
            json={
                "course_code": "SWE101",
                "course_name": "Intro to Software Engineering",
                "credits": 3,
                "department_id": "SWE",
            },
        )
        self.assertEqual(course_resp.status_code, 201)

        dept_detail = self.client.get("/departments/SWE")
        self.assertEqual(dept_detail.status_code, 200)
        self.assertEqual(len(dept_detail.get_json()["courses"]), 1)


if __name__ == "__main__":
    unittest.main()
