import streamlit as st
from supabase import create_client
import requests

SUPABASE_URL=""
SUPABASE_PUBLISHABLE_KEY=""


sup_obj = create_client(SUPABASE_URL,SUPABASE_PUBLISHABLE_KEY)
st.title("Trainers Profile")

id_matched_row = sup_obj.table("trainer_profiles").select("*").eq("user_id",st.session_state["id"]).execute()

if len(id_matched_row.data) == 0:
    st.write("no profile found for this trainer")

else:
    st.write(id_matched_row.data[0])

@st.dialog("UpdateProfile")
def UpdateProfiles(incoming_loggedin_trainer_id_for_update_profile):
    profile_data = id_matched_row.data[0]
    spec = st.text_input("specialization",placeholder="Enter your specialization",value=profile_data["specialization"])
    exp= st.number_input("Experience",placeholder="Enter your experience",value=profile_data["experience"])
    linkedin_url = st.text_input("Linkedin Url",placeholder="Enter your Linkedin url",value=profile_data["linkedin_url"])
    github_url = st.text_input("Github Url",placeholder="Enter your github url",value=profile_data["github_url"])
    
    if profile_data["profile_image_url"]:
        st.image(profile_data["profile_image_url"], caption="Current Profile Picture")
    
    pic=st.file_uploader("Upload new profile picture",type=["jpg","jpeg","png"])
    btn = st.button("Update")

    if btn:
        existing_img_url = profile_data["profile_image_url"]

        if pic is not None:
            file_name = "trainer_profile_pictures/"+pic.name
            sup_obj.storage.from_("profiles").upload(file_name,pic.getvalue())
            new_img_url = sup_obj.storage.from_("profiles").get_public_url(file_name)

        payload = {
            "specialization":spec,
            "experience":int(exp),
            "linkedin_url":linkedin_url,
            "github_url":github_url,
            "user_id":st.session_state["id"],
            "profile_image_url": new_img_url if pic is not None else existing_img_url

        }

        res = requests.put(f"http://127.0.0.1:8000/update_trainer_profile/{incoming_loggedin_trainer_id_for_update_profile}",json=payload)

        st.write(res.json())

@st.dialog("Trainer_profile")
def CreateProfiles():
    st.subheader("Trainer Profile Form")

    spec = st.text_input("specialization",placeholder="Enter your specialization")
    exp= st.number_input("Experience",placeholder="Enter your experience")
    linkedin_url = st.text_input("Linkedin Url",placeholder="Enter your Linkedin url")
    github_url = st.text_input("Github Url",placeholder="Enter your github url")
    pic=st.file_uploader("Upload your profile picture",type=["jpg","jpeg","png"])
    c_btn = st.button("Create")

    if c_btn:
        file_name = "trainer_profile_pictures/"+pic.name
        sup_obj.storage.from_("profiles").upload(file_name,pic.getvalue())
        img_url = sup_obj.storage.from_("profiles").get_public_url(file_name)
        
        payload = {
            "specialization":spec,
            "experience":int(exp),
            "linkedin_url":linkedin_url,
            "github_url":github_url,
            "user_id":st.session_state["id"],
            "profile_image_url":img_url
        }

        res = requests.post("http://127.0.0.1:8000/create_trainer_profile",json=payload)

        st.write(res)
        main_res=res.json()

        st.write(main_res)
        

        

col1,col2,col3 = st.columns(3)

with col1:
    c_p_b = st.button("Create Profile")
    if c_p_b:
        CreateProfiles()




with col2:
    u_p_b = st.button("Update Profile")
    if u_p_b:
        UpdateProfiles()

with col3:
    d_p_t = st.button("Delete Profile")
    if d_p_t:
        res = sup_obj.table("trainer_profiles").delete().eq("user_id",st.session_state["id"]).execute()
        st.write(res.json())
        st.rerun()