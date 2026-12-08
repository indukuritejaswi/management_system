import streamlit as st 


if not st.session_state.get("status",False):
    st.warning("Please Login")
    

elif st.session_state.get("role") != "Trainer":
    st.warning("Access Denied!")

else:
    st.title("Trainer Dashboard")
    st.write("Role:",st.session_state["role"])
    st.write("Id:",st.session_state["id"])

    st.divider()

    col1,col2 = st.columns(2)

    with col1:
        t_p_b = st.button("Trainer_Profile")
        if t_p_b:
            st.switch_page("pages/trainer_profile.py")

    with col2:
        t_s_f_b = st.button("My_students")
        if t_s_f_b:
            st.switch_page("pages/trainer_student_features.py")

    col3,col4 = st.columns(2)

    with col3:
        n_b = st.button("Notes")
        if n_b:
            st.switch_page("pages/notes.py")
        

    with col4:
        t_b = st.button("Tasks")
        if t_b:
            st.switch_page("pages/tasks.py")
    
