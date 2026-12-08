import streamlit as st

from supabase import create_client
import requests

SUPABASE_URL=""
SUPABASE_PUBLISHABLE_KEY=""


sup_obj = create_client(SUPABASE_URL,SUPABASE_PUBLISHABLE_KEY)


st.title("Notes")


st.divider()

@st.dialog("Edit Notes")
def EditNotes(notes_id):
    st.subheader("Edit Notes Form")

    res = sup_obj.table("notes").select("*").eq(
        "notes_id", notes_id
    ).eq("trainer_id", st.session_state["id"]).execute()

    note = res.data[0]

    title = st.text_input("Title", value=note["notes_title"])
    content = st.text_area("Content", value=note["content"])

    if note["notes_url"]:
        st.link_button("View Current Note", note["notes_url"])


    notes = st.file_uploader("Upload notes", type=["pdf", "docx","doc"])
    c_e_btn = st.button("Confirm Edit")


    if c_e_btn:

        new_notes_url = note["notes_url"]
        notes_size = note["notes_size"]
        notes_type = note["notes_type"]

        if notes is not None:
            file_name = "notes/" + notes.name

            sup_obj.storage.from_("notes").upload(
                file_name,
                notes.getvalue(),
                file_options={
                    "content-type": notes.type,
                    "upsert": "true"
                }
            )

            new_notes_url = sup_obj.storage.from_("notes").get_public_url(file_name)
            notes_size = notes.size
            notes_type = notes.name.split(".")[-1]

        payload = {
            "notes_title": title,
            "content": content,
            "notes_size": notes_size,
            "notes_type": notes_type,
            "notes_url": new_notes_url,
            "trainer_id": st.session_state["id"]
        }

        res = requests.put(
            f"http://127.0.0.1:8000/update_notes/{notes_id}",
            json=payload
        )

        if res.status_code == 200:
            st.success("Notes updated successfully!")
            st.rerun()
        else:
            st.error(res.text)



@st.dialog("Add Notes")
def AddNotes():
    st.subheader("Add Notes Form")

    title = st.text_input("Title", placeholder="Enter note title")
    content = st.text_area("Content", placeholder="Enter note content")
    notes = st.file_uploader("Upload notes", type=["pdf", "docx","doc"])
    c_a_btn = st.button("Confirm Add")


    if c_a_btn:
        if notes is None:
            st.error("Please upload a notes file.")
        else:
            file_name = "notes/" + notes.name
            sup_obj.storage.from_("notes").upload(file_name,notes.getvalue(),file_options={"content-type": notes.type, "upsert": "true"})

            new_notes_url = sup_obj.storage.from_("notes").get_public_url(file_name)  
            notes_size = notes.size
            notes_type = notes.name.split(".")[-1]
        payload = {
            "notes_title": title,
            "content": content,
            "notes_size": notes_size,
            "notes_type": notes_type,
            "notes_url":  new_notes_url,
            "trainer_id": st.session_state["id"]
        }

        res = requests.post("http://127.0.0.1:8000/add_notes",json=payload)

        if res.status_code == 200:
            st.success("Notes added successfully!")
            st.rerun()
        else:
            st.error(res.text)

        notes_res = sup_obj.table("notes").select("*").eq("trainer_id", st.session_state["id"]).execute()
        st.write("Fetched Notes:", notes_res.data)



a_n_b =st.button("Add Notes")
if a_n_b:
    AddNotes()



st.divider()
st.subheader("Your Notes")

notes_res = sup_obj.table("notes").select("*").eq(
    "trainer_id", st.session_state["id"]
).execute()

for note in notes_res.data:

    st.write(note["notes_title"])
    st.write("Content:", note["content"])
    col1, col2, col3 = st.columns(3)

    with col1:
        st.link_button(
    "Open File",
    note["notes_url"]
)
    with col2:
        if st.button("Edit", key=f"edit_{note['notes_id']}"):
            EditNotes(note["notes_id"])

    with col3:
        if st.button("Delete", key=f"delete_{note['notes_id']}"):

            trainer_id = st.session_state.get("id")

            res = requests.delete(f"http://127.0.0.1:8000/delete_notes/{note['notes_id']}",params={"trainer_id": trainer_id})

            if res.status_code == 200:
                st.success("Notes deleted successfully!")
                st.rerun()
            else:
                st.error(res.text)

    st.divider()
