import streamlit as st

st.title("Тест кнопок")

if 'counter' not in st.session_state:
    st.session_state.counter = 0

st.write(f"Счетчик нажатий: {st.session_state.counter}")

col1, col2, col3 = st.columns(3)

with col1:
    if st.button("Увеличить", key="btn_increase"):
        st.session_state.counter += 1
        st.rerun()

with col2:
    if st.button("Уменьшить", key="btn_decrease"):
        st.session_state.counter -= 1
        st.rerun()

with col3:
    if st.button("Сброс", key="btn_reset"):
        st.session_state.counter = 0
        st.rerun()

# Тест формы
with st.form("test_form"):
    name = st.text_input("Введите имя:")
    submitted = st.form_submit_button("Отправить")
    
    if submitted:
        st.success(f"Привет, {name}!")
        st.rerun()
