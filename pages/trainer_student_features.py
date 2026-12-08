import streamlit as st

st.title("My Students")

st.divider()

col1,col2,col3 = st.columns(3)
from supabase import create_client
import requests

SUPABASE_URL=""
SUPABASE_PUBLISHABLE_KEY=""


sup_obj = create_client(SUPABASE_URL,SUPABASE_PUBLISHABLE_KEY)


Student_matched_row = sup_obj.table("students").select("*").eq("user_id",st.session_state["id"]).execute()

if len(Student_matched_row.data) == 0:
    st.write("No students found for this trainer")


@st.dialog("Delete Student")
def DeleteStudent():
    st.subheader("Delete Student Form")

    stu_id = st.text_input("Student Id", placeholder="Enter student id")
    c_d_s_b = st.button("Confirm Delete")

    if c_d_s_b:
        payload = {
            "user_id": st.session_state["id"],
            "id": stu_id
        }

        res = requests.delete(f"http://127.0.0.1:8000/delete_student",json=payload)

        if res.status_code == 200:
            st.success("Student deleted successfully!")
            st.rerun()
        else:
            st.error(res.text)




@st.dialog("Edit Student")
def EditStudent():
    st.subheader("Edit Student Form")

    if "student_data" not in st.session_state:
        st.session_state.student_data = None

    stu_id = st.text_input("Enter Student ID")

    if st.button("Search Student"):
        st.session_state.student_data = None

        Student_matched_row = sup_obj.table("students").select("*").eq(
            "user_id", st.session_state["id"]
        ).eq("id", stu_id).execute()

        if len(Student_matched_row.data) == 0:
            st.error("No student found with this ID for this trainer")
        else:
            st.session_state.student_data = Student_matched_row.data[0]

    if st.session_state.student_data is not None:

        student_data = st.session_state.student_data

        name = st.text_input(
            "Name",
            value=student_data["student_name"]
        )

        course = st.text_input(
            "Course",
            value=student_data["student_course"]
        )

        trainer_list = ["Ram", "Shyam", "Mohan", "teju", "Gita"]

        t_name = st.selectbox(
            "Trainer Name",
            trainer_list,
            index=trainer_list.index(student_data["trainer_name"])
            if student_data["trainer_name"] in trainer_list else 0
        )

        student_email = st.text_input(
            "Student Email",
            value=student_data["student_email"]
        )

        if student_data["resume_url"]:
            st.link_button(
                "View Current Resume",
                student_data["resume_url"]
            )

        resume = st.file_uploader(
            "Upload new resume",
            type=["pdf", "docx", "doc"]
        )

        if st.button("Update Student"):

            new_resume_url = student_data["resume_url"]

            if resume is not None:
                file_name = "resumes/" + resume.name

                sup_obj.storage.from_("student_resumes").upload(
                    file_name,
                    resume.getvalue(),
                    file_options={
                        "content-type": "application/pdf",
                        "upsert": "true"
                    }
                )

                new_resume_url = sup_obj.storage.from_(
                    "student_resumes"
                ).get_public_url(file_name)

            payload = {
                "student_name": name,
                "student_course": course,
                "trainer_name": t_name,
                "user_id": st.session_state["id"],
                "resume_url": new_resume_url,
                "student_email": student_email
            }

            res = requests.put(
                f"http://127.0.0.1:8000/update_student/{student_data['id']}",
                json=payload
            )

            if res.status_code == 200:
                st.success("Student updated successfully!")
                st.session_state.student_data = None
                st.rerun()
            else:
                st.error(res.text)

@st.dialog("Add Student")
def AddStudent():
    st.subheader("Add Student Form")

    name = st.text_input("Name", placeholder="Enter your name")
    course = st.text_input("Course", placeholder="Enter your course")
    t_name = st.selectbox("Trainer Name",["Ram","Shyam","Mohan","teju","Gita"])
    resume = st.file_uploader("Upload Resume", type=["pdf", "docx","doc"])
    student_email = st.text_input("Student Email", placeholder="Enter student email")
    c_s_btn = st.button("Add")

    if c_s_btn:
        file_name = "resumes/"+resume.name
        sup_obj.storage.from_("student_resumes").upload(
    file_name,
    resume.getvalue(),
    file_options={
        "content-type": "application/pdf",
        "upsert": "true"
    }
)

        resume_url = sup_obj.storage.from_("student_resumes").get_public_url(file_name)

        payload = {
            "student_name":name,
            "student_course":course,
            "trainer_name":t_name,
            "resume_url":resume_url,
            "student_email": student_email,
            "user_id":st.session_state["id"]
        }

        res = requests.post("http://127.0.0.1:8000/add_student",json=payload)

        if res.status_code == 200:
            st.success("Student added successfully!")
            st.rerun()
        else:
            st.error(res.text)
students = sup_obj.table("students").select("*").eq(
    "user_id", st.session_state["id"]
).execute()

st.subheader("My Students")
st.dataframe(students.data)

with col1:
    a_s_b = st.button("Add Student")
    if a_s_b:
        AddStudent()

with col2:
    e_s_b = st.button("Edit Student")
    if e_s_b:
        EditStudent()

with col3:
    d_s_b = st.button("Delete Student")
    if d_s_b:
        DeleteStudent()

