import streamlit as st

from supabase import create_client
import requests

SUPABASE_URL=""
SUPABASE_PUBLISHABLE_KEY=""


sup_obj = create_client(SUPABASE_URL,SUPABASE_PUBLISHABLE_KEY)

st.title("Tasks")


st.divider()

@st.dialog("Edit Task")
def EditTask(task_id):
    st.subheader("Edit Task Form")

    res = sup_obj.table("tasks").select("*").eq(
        "task_id", task_id
    ).eq("trainer_id", st.session_state["id"]).execute()

    task = res.data[0]

    title = st.text_input("Title", value=task["task_title"])
    description = st.text_area("Description", value=task["task_description"])

    if task["task_url"]:
        st.link_button("View Current Task", task["task_url"])

    tasks = st.file_uploader("Upload task", type=["pdf", "docx","doc"])
    c_e_btn = st.button("Confirm Edit")


    if c_e_btn:

        new_task_url = task["task_url"]
        task_size = task["task_size"]
        task_type = task["task_type"]

        if tasks is not None:

            file_name = "tasks/" + tasks.name

            sup_obj.storage.from_("tasks").upload(
                file_name,
                tasks.getvalue(),
                file_options={
                    "content-type": tasks.type,
                    "upsert": "true"
                }
            )

            new_task_url = sup_obj.storage.from_("tasks").get_public_url(file_name)
            task_size = tasks.size
            task_type = tasks.name.split(".")[-1]

        payload = {
            "task_title": title,
            "task_description": description,
            "task_size": task_size,
            "task_type": task_type,
            "task_url": new_task_url,
            "trainer_id": st.session_state["id"]
        }

        res = requests.put(
            f"http://127.0.0.1:8000/update_tasks/{task_id}",
            json=payload
        )

        if res.status_code == 200:
            st.success("Tasks updated successfully!")
            st.rerun()
        else:
            st.error(res.text)


@st.dialog("Add Task")
def AddTask():
    st.subheader("Add Task Form")

    title = st.text_input("Title", placeholder="Enter task title")
    description = st.text_area("Description", placeholder="Enter task description")
    tasks = st.file_uploader("Upload task", type=["pdf", "docx","doc"])
    a_btn = st.button("Add")

    if a_btn:
        if tasks is None:
            st.error("Please upload a task file.")
        else:
            file_name = "tasks/" + tasks.name
            sup_obj.storage.from_("tasks").upload(file_name,tasks.getvalue(),file_options={"content-type": tasks.type, "upsert": "true"})

            task_url = sup_obj.storage.from_("tasks").get_public_url(file_name)
            task_size = tasks.size
            task_type = tasks.name.split(".")[-1]

            payload = {
                "task_title": title,
                "task_description": description,
                "task_size": task_size,
                "task_type": task_type,
                "task_url": task_url,
                "trainer_id": st.session_state["id"]
            }

            res = requests.post("http://127.0.0.1:8000/add_task", json=payload)

            if res.status_code == 200:
                st.success("Tasks added successfully!")
                st.rerun()
            else:
                st.error(res.text)
            

a_t_b = st.button("Add Task")
if a_t_b:
    AddTask()


tasks_res = sup_obj.table("tasks").select("*").eq("trainer_id",st.session_state["id"]).execute()

for task in tasks_res.data:

    st.write(task["task_title"])
    st.write("Description:", task["task_description"])
    col1, col2, col3 = st.columns(3)

    with col1:
        st.link_button(
    "Open File",
    task["task_url"]
)
    with col2:
        if st.button("Edit", key=f"edit_{task['task_id']}"):
            EditTask(task["task_id"])

    with col3:
        if st.button("Delete", key=f"delete_{task['task_id']}"):

            trainer_id = st.session_state.get("id")

            res = requests.delete(f"http://127.0.0.1:8000/delete_tasks/{task['task_id']}",params={"trainer_id": trainer_id})

            if res.status_code == 200:
                st.success("Tasks deleted successfully!")
                st.rerun()
            else:
                st.error(res.text)

    st.divider()
