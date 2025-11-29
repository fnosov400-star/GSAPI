"""
Главная точка входа в приложение
Перенаправляет на страницу входа/регистрации
"""

import streamlit as st

def main():
    """Главная функция - перенаправление на страницу входа"""
    
    # Настройка страницы
    st.set_page_config(
        page_title="GEO Analyzer Pro",
        page_icon="🔍",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Показываем загрузочный экран при перенаправлении
    st.markdown("""
    <div style="text-align: center; margin-top: 20vh;">
        <div style="font-size: 4rem; margin-bottom: 1rem;">🔍</div>
        <h1 style="color: #3b82f6; margin-bottom: 1rem;">GEO Analyzer Pro</h1>
        <p style="color: #64748b;">Перенаправляем на страницу входа...</p>
        <div style="margin-top: 2rem;">
            <div style="width: 40px; height: 40px; border: 4px solid #e2e8f0; border-top: 4px solid #3b82f6; border-radius: 50%; animation: spin 1s linear infinite; margin: 0 auto;"></div>
        </div>
        <style>
            @keyframes spin {
                0% { transform: rotate(0deg); }
                100% { transform: rotate(360deg); }
            }
        </style>
    </div>
    """, unsafe_allow_html=True)
    
    # Перенаправляем на страницу входа
    st.switch_page("entry_page.py")

if __name__ == "__main__":
    main()
