import streamlit as st

from fastapi import FastAPI
from supabase import create_client


fastapi_obj=FastAPI()

SUPABASE_URL=""
SUPABASE_PUBLISHABLE_KEY=""


sup_obj=create_client(SUPABASE_URL,SUPABASE_PUBLISHABLE_KEY)

@fastapi_obj.put("/update_tasks/{task_id}")
def update_task(task_id: str, incoming_data: dict):
    res = sup_obj.table("tasks").update(incoming_data).eq("task_id", task_id).eq("trainer_id", incoming_data["trainer_id"]).execute()

    return {
        "message": "Task updated successfully",
        "data": res.data
    }

@fastapi_obj.post("/add_task")
def add_task(incoming_data_from_add_task:dict):
    res_from_tasks_table = sup_obj.table("tasks").insert(incoming_data_from_add_task).execute()
    print(res_from_tasks_table)
    main_res = res_from_tasks_table.data[0]
    return {
        "task_title":main_res["task_title"],
        "task_description":main_res["task_description"],
        "task_size":main_res["task_size"],
        "task_type":main_res["task_type"],
        "task_url": main_res["task_url"],
        "trainer_id": main_res["trainer_id"]
    }


@fastapi_obj.delete("/delete_notes/{notes_id}")
def delete_notes(notes_id: str, trainer_id: str):

    res = sup_obj.table("notes").delete().eq(
        "notes_id", notes_id
    ).eq(
        "trainer_id", trainer_id
    ).execute()

    return {
        "message": "Notes deleted successfully",
        "data": res.data
    }

@fastapi_obj.put("/update_notes/{notes_id}")
def update_notes(notes_id: str, incoming_data: dict):

    res = sup_obj.table("notes").update(incoming_data).eq("notes_id", notes_id).eq("trainer_id", incoming_data["trainer_id"]).execute()


    return {
        "message": "Notes updated successfully",
        "data": res.data
    }


@fastapi_obj.post("/add_notes")
def add_notes(incoming_data_from_add_notes: dict):
    res_from_notes_table = sup_obj.table("notes").insert(incoming_data_from_add_notes).execute()
    print(res_from_notes_table)
    main_res = res_from_notes_table.data[0]
    return {
        "notes_title": main_res["notes_title"],
        "content": main_res["content"],
        "notes_size": main_res["notes_size"],
        "notes_type": main_res["notes_type"],
        "notes_url": main_res["notes_url"],
        "trainer_id": main_res["trainer_id"]
    }

@fastapi_obj.put("/update_student/{student_id}")
def UpdateStudent(student_id: str, payload: dict):
    res = sup_obj.table("students").update(payload).eq("id", student_id).eq("user_id", payload["user_id"]).execute()
    main_res=res.data[0]

    return {
        "msg " : "profile updated successfully"
    }

@fastapi_obj.delete("/delete_student")
def delete_trainer__(incoming_data_from_delete_student: dict):
    res = sup_obj.table("students").delete().eq("user_id",incoming_data_from_delete_student["user_id"]).eq("id",incoming_data_from_delete_student["id"]).execute()
    print(res.data)
    return{
        "msg":"profile deleted successfully",
        "data" : res.data
    }
    

@fastapi_obj.post("/add_student")
def add_student(incoming_data_from_add_student:dict):
    res_from_students_table = sup_obj.table("students").insert(incoming_data_from_add_student).execute()
    print(res_from_students_table)
    main_res = res_from_students_table.data[0]
    return {
        "name":main_res["student_name"],
        "course":main_res["student_course"],
        "trainer_name":main_res["trainer_name"],
        "resume_url": main_res["resume_url"]
    }


@fastapi_obj.put("/update_trainer_profile/{incoming_loggedin_trainer_id_for_update_profile}")
def UpdateProfile_(incoming_loggedin_trainer_id_for_update_profile:str , payload: dict):
    res = sup_obj.table("trainer_profiles").update(payload).eq("user_id", incoming_loggedin_trainer_id_for_update_profile).execute()
    main_res=res.data[0]

    return {
        "msg " : "profile updated successfully"
    }

@fastapi_obj.delete("/delete_trainer_profile/{loggedin_trainer_id}")
def delete_trainer__(loggedin_trainer_id: str):
    sup_obj.table("trainer_profiles").delete().eq("user_id",loggedin_trainer_id).execute()
    return{
        "msg":"profile deleted successfully"
    }
   


@fastapi_obj.post("/create_trainer_profile")
def create_profile(incoming_data_from_create_profile:dict):
    res_from_trainer_profiles_table = sup_obj.table("trainer_profiles").insert(incoming_data_from_create_profile).execute()
    print(res_from_trainer_profiles_table)
    main_res = res_from_trainer_profiles_table.data[0]
    return {
        "spec":main_res["specialization"],
        "exp":main_res["experience"],
        "linkedin_url":main_res["linkedin_url"],
        "github_url":main_res["github_url"],
        "img": main_res["profile_image_url"]
    }

@fastapi_obj.post("/login")
def login__(incoming_data_from_login_form : dict):
    matched_row_from_table=sup_obj.table("users").select("*").eq("email",incoming_data_from_login_form["email"]).eq("password",incoming_data_from_login_form["password"]).eq("role",incoming_data_from_login_form["role"]).execute()
    print(matched_row_from_table)

    list__=matched_row_from_table.data

    list__=matched_row_from_table.data
    
        
    
    return {
        "message":"login successful",
        "id":list__[0]["id"],
        "role":list__[0]["role"],
        "email":list__[0]["email"]
        }
    

    

    return {
        "message":"login successful",
        "id":list__[0]["id"],
        "role":list__[0]["role"],
        "email":list__[0]["email"]
    }


@fastapi_obj.post("/registration")
def reg__(incoming_data_from_reg_form : dict): 
    print(incoming_data_from_reg_form)

    res_from_table=sup_obj.table("users").insert(incoming_data_from_reg_form).execute()
    print(res_from_table,"res from supabase")

    if res_from_table.data:
        return {
            "message":"successfully registered"
        }

