"""Simple Tkinter GUI for the UML Student Class Diagram implementation."""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk

from course import Course
from department import Department
from student import Student


class StudentManagementGUI:
    """Desktop GUI for managing Departments, Courses, and Students."""

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Student Class Diagram - Management GUI")
        self.root.geometry("1020x660")
        self.root.minsize(900, 580)

        # In-memory domain model stores
        self.departments: dict[str, Department] = {}
        self.courses: dict[str, Course] = {}
        self.students: dict[str, Student] = {}

        self._configure_style()
        self._seed_data()
        self._build_ui()
        self._refresh_all()

    def _configure_style(self) -> None:
        style = ttk.Style(self.root)
        available = style.theme_names()
        for preferred in ("clam", "alt", "default"):
            if preferred in available:
                style.theme_use(preferred)
                break

        style.configure("Header.TLabel", font=("TkDefaultFont", 14, "bold"))
        style.configure("Subheader.TLabel", font=("TkDefaultFont", 10))
        style.configure("Section.TLabelframe.Label", font=("TkDefaultFont", 10, "bold"))

    def _seed_data(self) -> None:
        """Populate initial sample data matching main.py."""
        com_dept = Department("COM", "Computer Engineering - Near East University")
        self.departments[com_dept.department_id] = com_dept

        ict_course = Course("AII003", "Information and Communication Technologies", 3)
        oop_course = Course("AII409", "Object-Oriented Programming II", 4)
        cyber_course = Course("AII435", "Cybersecurity", 3)

        for course in (ict_course, oop_course, cyber_course):
            com_dept.add_course(course)
            self.courses[course.course_code] = course

        student = Student(
            student_id="20231882",
            name="Eray Okuslug",
            email="20231882@std.neu.edu.tr",
            gpa=3.50,
            department=com_dept,
        )
        student.enroll_in_course(ict_course)
        student.enroll_in_course(oop_course)
        self.students[student.student_id] = student

    def _build_ui(self) -> None:
        # Top header
        header_frame = ttk.Frame(self.root, padding=(14, 10))
        header_frame.pack(fill=tk.X)

        ttk.Label(
            header_frame,
            text="Student Class Diagram — Management System",
            style="Header.TLabel",
        ).pack(side=tk.LEFT)

        self.stats_var = tk.StringVar()
        ttk.Label(
            header_frame,
            textvariable=self.stats_var,
            style="Subheader.TLabel",
        ).pack(side=tk.RIGHT)

        # Notebook tabs
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=12, pady=(0, 12))

        self.students_tab = ttk.Frame(self.notebook, padding=10)
        self.courses_tab = ttk.Frame(self.notebook, padding=10)
        self.departments_tab = ttk.Frame(self.notebook, padding=10)

        self.notebook.add(self.students_tab, text="Students")
        self.notebook.add(self.courses_tab, text="Courses")
        self.notebook.add(self.departments_tab, text="Departments")

        self._build_students_tab()
        self._build_courses_tab()
        self._build_departments_tab()

    # ------------------------------------------------------------------
    # Students Tab
    # ------------------------------------------------------------------
    def _build_students_tab(self) -> None:
        self.students_tab.columnconfigure(0, weight=3)
        self.students_tab.columnconfigure(1, weight=2)
        self.students_tab.rowconfigure(0, weight=1)

        # Left: Student table + details
        left_frame = ttk.Frame(self.students_tab)
        left_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        left_frame.rowconfigure(0, weight=3)
        left_frame.rowconfigure(1, weight=2)
        left_frame.columnconfigure(0, weight=1)

        list_frame = ttk.LabelFrame(left_frame, text="Students", style="Section.TLabelframe", padding=6)
        list_frame.grid(row=0, column=0, sticky="nsew", pady=(0, 8))
        list_frame.rowconfigure(0, weight=1)
        list_frame.columnconfigure(0, weight=1)

        columns = ("id", "name", "email", "gpa", "dept", "courses")
        self.student_tree = ttk.Treeview(list_frame, columns=columns, show="headings", selectmode="browse")
        self.student_tree.heading("id", text="Student ID")
        self.student_tree.heading("name", text="Name")
        self.student_tree.heading("email", text="Email")
        self.student_tree.heading("gpa", text="GPA")
        self.student_tree.heading("dept", text="Dept")
        self.student_tree.heading("courses", text="Courses")

        self.student_tree.column("id", width=85, anchor=tk.CENTER)
        self.student_tree.column("name", width=130)
        self.student_tree.column("email", width=165)
        self.student_tree.column("gpa", width=55, anchor=tk.CENTER)
        self.student_tree.column("dept", width=60, anchor=tk.CENTER)
        self.student_tree.column("courses", width=65, anchor=tk.CENTER)

        self.student_tree.grid(row=0, column=0, sticky="nsew")
        self.student_tree.bind("<<TreeviewSelect>>", self._on_student_select)

        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.student_tree.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.student_tree.configure(yscrollcommand=scrollbar.set)

        info_frame = ttk.LabelFrame(left_frame, text="Selected Student Info", style="Section.TLabelframe", padding=6)
        info_frame.grid(row=1, column=0, sticky="nsew")
        info_frame.rowconfigure(0, weight=1)
        info_frame.columnconfigure(0, weight=1)

        self.student_info_text = tk.Text(info_frame, height=7, state=tk.DISABLED, wrap=tk.WORD)
        self.student_info_text.grid(row=0, column=0, sticky="nsew")

        # Right: Forms & Enrollment
        right_frame = ttk.Frame(self.students_tab)
        right_frame.grid(row=0, column=1, sticky="nsew")
        right_frame.columnconfigure(0, weight=1)

        # Add Student form
        add_frame = ttk.LabelFrame(right_frame, text="Add New Student", style="Section.TLabelframe", padding=8)
        add_frame.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        add_frame.columnconfigure(1, weight=1)

        self.stu_id_var = tk.StringVar()
        self.stu_name_var = tk.StringVar()
        self.stu_email_var = tk.StringVar()
        self.stu_gpa_var = tk.StringVar()
        self.stu_dept_var = tk.StringVar()

        fields = [
            ("Student ID:", self.stu_id_var),
            ("Full Name:", self.stu_name_var),
            ("Email:", self.stu_email_var),
            ("GPA (0.0-4.0):", self.stu_gpa_var),
        ]
        for row_idx, (label, var) in enumerate(fields):
            ttk.Label(add_frame, text=label).grid(row=row_idx, column=0, sticky="w", pady=2, padx=(0, 6))
            ttk.Entry(add_frame, textvariable=var).grid(row=row_idx, column=1, sticky="ew", pady=2)

        ttk.Label(add_frame, text="Department:").grid(row=4, column=0, sticky="w", pady=2, padx=(0, 6))
        self.stu_dept_combo = ttk.Combobox(add_frame, textvariable=self.stu_dept_var, state="readonly")
        self.stu_dept_combo.grid(row=4, column=1, sticky="ew", pady=2)

        btn_row = ttk.Frame(add_frame)
        btn_row.grid(row=5, column=0, columnspan=2, sticky="ew", pady=(8, 0))
        ttk.Button(btn_row, text="Add Student", command=self._add_student).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(0, 4))
        ttk.Button(btn_row, text="Delete Selected", command=self._delete_student).pack(side=tk.LEFT, expand=True, fill=tk.X)

        # Update GPA form
        gpa_frame = ttk.LabelFrame(right_frame, text="Update Selected Student GPA", style="Section.TLabelframe", padding=8)
        gpa_frame.grid(row=1, column=0, sticky="ew", pady=(0, 8))
        gpa_frame.columnconfigure(1, weight=1)

        self.new_gpa_var = tk.StringVar()
        ttk.Label(gpa_frame, text="New GPA:").grid(row=0, column=0, sticky="w", padx=(0, 6))
        ttk.Entry(gpa_frame, textvariable=self.new_gpa_var, width=12).grid(row=0, column=1, sticky="ew", padx=(0, 6))
        ttk.Button(gpa_frame, text="Update GPA", command=self._update_gpa).grid(row=0, column=2)

        # Course Enrollment form
        enroll_frame = ttk.LabelFrame(right_frame, text="Course Enrollment (Selected Student)", style="Section.TLabelframe", padding=8)
        enroll_frame.grid(row=2, column=0, sticky="ew")
        enroll_frame.columnconfigure(1, weight=1)

        self.enroll_course_var = tk.StringVar()
        ttk.Label(enroll_frame, text="Course:").grid(row=0, column=0, sticky="w", padx=(0, 6))
        self.enroll_course_combo = ttk.Combobox(enroll_frame, textvariable=self.enroll_course_var, state="readonly")
        self.enroll_course_combo.grid(row=0, column=1, sticky="ew", pady=2)

        enroll_btns = ttk.Frame(enroll_frame)
        enroll_btns.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(8, 0))
        ttk.Button(enroll_btns, text="Enroll in Course", command=self._enroll_course).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(0, 4))
        ttk.Button(enroll_btns, text="Drop Course", command=self._drop_course).pack(side=tk.LEFT, expand=True, fill=tk.X)

    # ------------------------------------------------------------------
    # Courses Tab
    # ------------------------------------------------------------------
    def _build_courses_tab(self) -> None:
        self.courses_tab.columnconfigure(0, weight=3)
        self.courses_tab.columnconfigure(1, weight=2)
        self.courses_tab.rowconfigure(0, weight=1)

        left_frame = ttk.Frame(self.courses_tab)
        left_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        left_frame.rowconfigure(0, weight=3)
        left_frame.rowconfigure(1, weight=2)
        left_frame.columnconfigure(0, weight=1)

        list_frame = ttk.LabelFrame(left_frame, text="Courses", style="Section.TLabelframe", padding=6)
        list_frame.grid(row=0, column=0, sticky="nsew", pady=(0, 8))
        list_frame.rowconfigure(0, weight=1)
        list_frame.columnconfigure(0, weight=1)

        columns = ("code", "name", "credits", "enrolled")
        self.course_tree = ttk.Treeview(list_frame, columns=columns, show="headings", selectmode="browse")
        self.course_tree.heading("code", text="Code")
        self.course_tree.heading("name", text="Course Name")
        self.course_tree.heading("credits", text="Credits")
        self.course_tree.heading("enrolled", text="Enrolled Students")

        self.course_tree.column("code", width=90, anchor=tk.CENTER)
        self.course_tree.column("name", width=260)
        self.course_tree.column("credits", width=70, anchor=tk.CENTER)
        self.course_tree.column("enrolled", width=120, anchor=tk.CENTER)

        self.course_tree.grid(row=0, column=0, sticky="nsew")
        self.course_tree.bind("<<TreeviewSelect>>", self._on_course_select)

        info_frame = ttk.LabelFrame(left_frame, text="Selected Course Info", style="Section.TLabelframe", padding=6)
        info_frame.grid(row=1, column=0, sticky="nsew")
        info_frame.rowconfigure(0, weight=1)
        info_frame.columnconfigure(0, weight=1)

        self.course_info_text = tk.Text(info_frame, height=6, state=tk.DISABLED, wrap=tk.WORD)
        self.course_info_text.grid(row=0, column=0, sticky="nsew")

        # Add Course form
        add_frame = ttk.LabelFrame(self.courses_tab, text="Add New Course", style="Section.TLabelframe", padding=10)
        add_frame.grid(row=0, column=1, sticky="new")
        add_frame.columnconfigure(1, weight=1)

        self.course_code_var = tk.StringVar()
        self.course_name_var = tk.StringVar()
        self.course_credits_var = tk.StringVar()
        self.course_dept_var = tk.StringVar()

        ttk.Label(add_frame, text="Course Code:").grid(row=0, column=0, sticky="w", pady=3, padx=(0, 6))
        ttk.Entry(add_frame, textvariable=self.course_code_var).grid(row=0, column=1, sticky="ew", pady=3)

        ttk.Label(add_frame, text="Course Name:").grid(row=1, column=0, sticky="w", pady=3, padx=(0, 6))
        ttk.Entry(add_frame, textvariable=self.course_name_var).grid(row=1, column=1, sticky="ew", pady=3)

        ttk.Label(add_frame, text="Credits:").grid(row=2, column=0, sticky="w", pady=3, padx=(0, 6))
        ttk.Entry(add_frame, textvariable=self.course_credits_var).grid(row=2, column=1, sticky="ew", pady=3)

        ttk.Label(add_frame, text="Department:").grid(row=3, column=0, sticky="w", pady=3, padx=(0, 6))
        self.course_dept_combo = ttk.Combobox(add_frame, textvariable=self.course_dept_var, state="readonly")
        self.course_dept_combo.grid(row=3, column=1, sticky="ew", pady=3)

        ttk.Button(add_frame, text="Add Course", command=self._add_course).grid(
            row=4, column=0, columnspan=2, sticky="ew", pady=(10, 0)
        )

    # ------------------------------------------------------------------
    # Departments Tab
    # ------------------------------------------------------------------
    def _build_departments_tab(self) -> None:
        self.departments_tab.columnconfigure(0, weight=3)
        self.departments_tab.columnconfigure(1, weight=2)
        self.departments_tab.rowconfigure(0, weight=1)

        left_frame = ttk.Frame(self.departments_tab)
        left_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        left_frame.rowconfigure(0, weight=3)
        left_frame.rowconfigure(1, weight=2)
        left_frame.columnconfigure(0, weight=1)

        list_frame = ttk.LabelFrame(left_frame, text="Departments", style="Section.TLabelframe", padding=6)
        list_frame.grid(row=0, column=0, sticky="nsew", pady=(0, 8))
        list_frame.rowconfigure(0, weight=1)
        list_frame.columnconfigure(0, weight=1)

        columns = ("id", "name", "courses")
        self.dept_tree = ttk.Treeview(list_frame, columns=columns, show="headings", selectmode="browse")
        self.dept_tree.heading("id", text="Dept ID")
        self.dept_tree.heading("name", text="Department Name")
        self.dept_tree.heading("courses", text="Courses Offered")

        self.dept_tree.column("id", width=90, anchor=tk.CENTER)
        self.dept_tree.column("name", width=310)
        self.dept_tree.column("courses", width=110, anchor=tk.CENTER)

        self.dept_tree.grid(row=0, column=0, sticky="nsew")
        self.dept_tree.bind("<<TreeviewSelect>>", self._on_dept_select)

        info_frame = ttk.LabelFrame(left_frame, text="Selected Department Info", style="Section.TLabelframe", padding=6)
        info_frame.grid(row=1, column=0, sticky="nsew")
        info_frame.rowconfigure(0, weight=1)
        info_frame.columnconfigure(0, weight=1)

        self.dept_info_text = tk.Text(info_frame, height=6, state=tk.DISABLED, wrap=tk.WORD)
        self.dept_info_text.grid(row=0, column=0, sticky="nsew")

        # Add Department form
        add_frame = ttk.LabelFrame(self.departments_tab, text="Add New Department", style="Section.TLabelframe", padding=10)
        add_frame.grid(row=0, column=1, sticky="new")
        add_frame.columnconfigure(1, weight=1)

        self.dept_id_var = tk.StringVar()
        self.dept_name_var = tk.StringVar()

        ttk.Label(add_frame, text="Department ID:").grid(row=0, column=0, sticky="w", pady=3, padx=(0, 6))
        ttk.Entry(add_frame, textvariable=self.dept_id_var).grid(row=0, column=1, sticky="ew", pady=3)

        ttk.Label(add_frame, text="Department Name:").grid(row=1, column=0, sticky="w", pady=3, padx=(0, 6))
        ttk.Entry(add_frame, textvariable=self.dept_name_var).grid(row=1, column=1, sticky="ew", pady=3)

        ttk.Button(add_frame, text="Add Department", command=self._add_department).grid(
            row=2, column=0, columnspan=2, sticky="ew", pady=(10, 0)
        )

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------
    @staticmethod
    def _set_text(widget: tk.Text, content: str) -> None:
        widget.configure(state=tk.NORMAL)
        widget.delete("1.0", tk.END)
        widget.insert(tk.END, content)
        widget.configure(state=tk.DISABLED)

    def _selected_student_id(self) -> str | None:
        selection = self.student_tree.selection()
        return selection[0] if selection else None

    def _refresh_all(self) -> None:
        self.stats_var.set(
            f"Departments: {len(self.departments)}  |  "
            f"Courses: {len(self.courses)}  |  "
            f"Students: {len(self.students)}"
        )

        # Refresh dropdowns
        dept_ids = list(self.departments.keys())
        self.stu_dept_combo["values"] = dept_ids
        self.course_dept_combo["values"] = dept_ids
        if dept_ids:
            if self.stu_dept_var.get() not in dept_ids:
                self.stu_dept_var.set(dept_ids[0])
            if self.course_dept_var.get() not in dept_ids:
                self.course_dept_var.set(dept_ids[0])

        course_codes = list(self.courses.keys())
        self.enroll_course_combo["values"] = course_codes
        if course_codes and self.enroll_course_var.get() not in course_codes:
            self.enroll_course_var.set(course_codes[0])

        # Refresh student table
        selected_student = self._selected_student_id()
        for item in self.student_tree.get_children():
            self.student_tree.delete(item)
        for student in self.students.values():
            self.student_tree.insert(
                "",
                tk.END,
                iid=student.student_id,
                values=(
                    student.student_id,
                    student.name,
                    student.email,
                    f"{student.gpa:.2f}",
                    student.department.department_id,
                    len(student.enrolled_courses),
                ),
            )
        if selected_student and selected_student in self.students:
            self.student_tree.selection_set(selected_student)
            self._set_text(self.student_info_text, self.students[selected_student].get_student_info())
        else:
            self._set_text(self.student_info_text, "Select a student to view details.")

        # Refresh course table
        selected_course = self.course_tree.selection()[0] if self.course_tree.selection() else None
        for item in self.course_tree.get_children():
            self.course_tree.delete(item)
        for course in self.courses.values():
            self.course_tree.insert(
                "",
                tk.END,
                iid=course.course_code,
                values=(
                    course.course_code,
                    course.course_name,
                    course.credits,
                    len(course.enrolled_students),
                ),
            )
        if selected_course and selected_course in self.courses:
            self.course_tree.selection_set(selected_course)
            self._set_text(self.course_info_text, self.courses[selected_course].get_course_info())
        else:
            self._set_text(self.course_info_text, "Select a course to view details.")

        # Refresh department table
        selected_dept = self.dept_tree.selection()[0] if self.dept_tree.selection() else None
        for item in self.dept_tree.get_children():
            self.dept_tree.delete(item)
        for dept in self.departments.values():
            self.dept_tree.insert(
                "",
                tk.END,
                iid=dept.department_id,
                values=(dept.department_id, dept.department_name, len(dept.courses)),
            )
        if selected_dept and selected_dept in self.departments:
            self.dept_tree.selection_set(selected_dept)
            self._set_text(self.dept_info_text, self.departments[selected_dept].get_department_info())
        else:
            self._set_text(self.dept_info_text, "Select a department to view details.")

    # ------------------------------------------------------------------
    # Event Handlers
    # ------------------------------------------------------------------
    def _on_student_select(self, _event: tk.Event) -> None:
        student_id = self._selected_student_id()
        if student_id and student_id in self.students:
            student = self.students[student_id]
            self._set_text(self.student_info_text, student.get_student_info())
            self.new_gpa_var.set(f"{student.gpa:.2f}")

    def _on_course_select(self, _event: tk.Event) -> None:
        selection = self.course_tree.selection()
        if selection and selection[0] in self.courses:
            self._set_text(self.course_info_text, self.courses[selection[0]].get_course_info())

    def _on_dept_select(self, _event: tk.Event) -> None:
        selection = self.dept_tree.selection()
        if selection and selection[0] in self.departments:
            self._set_text(self.dept_info_text, self.departments[selection[0]].get_department_info())

    # ------------------------------------------------------------------
    # Actions
    # ------------------------------------------------------------------
    def _add_student(self) -> None:
        student_id = self.stu_id_var.get().strip()
        if student_id in self.students:
            messagebox.showerror("Duplicate ID", f"Student '{student_id}' already exists.")
            return

        dept = self.departments.get(self.stu_dept_var.get().strip())
        if dept is None:
            messagebox.showerror("Missing Department", "Please select a valid department.")
            return

        try:
            gpa = float(self.stu_gpa_var.get().strip())
            student = Student(
                student_id=student_id,
                name=self.stu_name_var.get(),
                email=self.stu_email_var.get(),
                gpa=gpa,
                department=dept,
            )
        except ValueError as exc:
            messagebox.showerror("Invalid Input", str(exc))
            return

        self.students[student.student_id] = student
        self.stu_id_var.set("")
        self.stu_name_var.set("")
        self.stu_email_var.set("")
        self.stu_gpa_var.set("")
        self._refresh_all()
        self.student_tree.selection_set(student.student_id)
        self._set_text(self.student_info_text, student.get_student_info())

    def _delete_student(self) -> None:
        student_id = self._selected_student_id()
        if not student_id:
            messagebox.showwarning("No Selection", "Please select a student to delete.")
            return

        student = self.students.pop(student_id)
        for course in student.enrolled_courses:
            student.drop_course(course)
        self._refresh_all()

    def _update_gpa(self) -> None:
        student_id = self._selected_student_id()
        if not student_id:
            messagebox.showwarning("No Selection", "Please select a student first.")
            return

        try:
            new_gpa = float(self.new_gpa_var.get().strip())
            self.students[student_id].update_gpa(new_gpa)
        except ValueError as exc:
            messagebox.showerror("Invalid GPA", str(exc))
            return

        self._refresh_all()

    def _enroll_course(self) -> None:
        student_id = self._selected_student_id()
        if not student_id:
            messagebox.showwarning("No Selection", "Please select a student first.")
            return

        course = self.courses.get(self.enroll_course_var.get().strip())
        if course is None:
            messagebox.showerror("Missing Course", "Please select a valid course.")
            return

        if not self.students[student_id].enroll_in_course(course):
            messagebox.showinfo("Already Enrolled", f"Student '{student_id}' is already enrolled in {course.course_code}.")
            return

        self._refresh_all()

    def _drop_course(self) -> None:
        student_id = self._selected_student_id()
        if not student_id:
            messagebox.showwarning("No Selection", "Please select a student first.")
            return

        course = self.courses.get(self.enroll_course_var.get().strip())
        if course is None:
            messagebox.showerror("Missing Course", "Please select a valid course.")
            return

        if not self.students[student_id].drop_course(course):
            messagebox.showinfo("Not Enrolled", f"Student '{student_id}' is not enrolled in {course.course_code}.")
            return

        self._refresh_all()

    def _add_course(self) -> None:
        code = self.course_code_var.get().strip()
        if code in self.courses:
            messagebox.showerror("Duplicate Course", f"Course '{code}' already exists.")
            return

        dept = self.departments.get(self.course_dept_var.get().strip())
        if dept is None:
            messagebox.showerror("Missing Department", "Please select a valid department.")
            return

        try:
            credits_val = int(self.course_credits_var.get().strip())
            course = Course(code, self.course_name_var.get(), credits_val)
        except ValueError as exc:
            messagebox.showerror("Invalid Input", str(exc))
            return

        self.courses[course.course_code] = course
        dept.add_course(course)
        self.course_code_var.set("")
        self.course_name_var.set("")
        self.course_credits_var.set("")
        self._refresh_all()
        self.course_tree.selection_set(course.course_code)
        self._set_text(self.course_info_text, course.get_course_info())

    def _add_department(self) -> None:
        dept_id = self.dept_id_var.get().strip()
        if dept_id in self.departments:
            messagebox.showerror("Duplicate Department", f"Department '{dept_id}' already exists.")
            return

        try:
            dept = Department(dept_id, self.dept_name_var.get())
        except ValueError as exc:
            messagebox.showerror("Invalid Input", str(exc))
            return

        self.departments[dept.department_id] = dept
        self.dept_id_var.set("")
        self.dept_name_var.set("")
        self._refresh_all()
        self.dept_tree.selection_set(dept.department_id)
        self._set_text(self.dept_info_text, dept.get_department_info())


def main() -> None:
    root = tk.Tk()
    StudentManagementGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
