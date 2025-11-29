"""
Страница входа/регистрации - первая страница приложения
"""

import streamlit as st
from datetime import datetime
from auth.service import AuthService
from ui.modern_styles import apply_modern_styles, modern_card, modern_alert
from config import AUTH_CONFIG

def show_entry_page():
    """Отображает страницу входа/регистрации"""
    
    # Применяем современные стили
    apply_modern_styles()
    
    # Инициализация состояния
    if 'auth_tab' not in st.session_state:
        st.session_state.auth_tab = 'login'
    
    # Главный заголовок
    st.markdown("""
    <div style="text-align: center; margin-top: 10vh;">
        <h1 class="modern-header">GEO Analyzer Pro</h1>
        <p class="modern-subheader">Расширенный анализ дружелюбности сайтов для генеративного поиска с AI</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Контейнер для формы аутентификации
    col_left, col_center, col_right = st.columns([1, 2, 1])
    
    with col_center:
        # Табы для переключения между входом и регистрацией
        st.markdown("""
        <div class="modern-tabs" style="margin: 2rem 0;">
        """, unsafe_allow_html=True)
        
        col_login, col_register = st.columns(2)
        
        with col_login:
            if st.button(
                "🔐 Вход", 
                key="tab_login",
                use_container_width=True,
                type="primary" if st.session_state.get('auth_tab') == 'login' else "secondary"
            ):
                st.session_state.auth_tab = 'login'
                st.rerun()
        
        with col_register:
            if st.button(
                "📝 Регистрация", 
                key="tab_register",
                use_container_width=True,
                type="primary" if st.session_state.get('auth_tab') == 'register' else "secondary"
            ):
                st.session_state.auth_tab = 'register'
                st.rerun()
        
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Контент табов
        if st.session_state.get('auth_tab') == 'login':
            show_login_form()
        else:
            show_register_form()
        
        # Информационные карточки
        st.markdown('<br><br>', unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown(modern_card(
                title="🚀 Что вы получите?",
                content="""
                • **AI-анализ GEO** - Оценка дружелюбности для генеративного поиска<br>
                • **Конкурентный анализ** - Сравнение с лидерами ниши<br>
                • **SEO аудит** - Полная проверка оптимизации<br>
                • **История анализов** - Сохранение всех результатов<br>
                • **Экспорт отчетов** - Загрузка в различных форматах
                """,
                class_name="modern-card-elevated"
            ), unsafe_allow_html=True)
        
        with col2:
            st.markdown(modern_card(
                title="🤖 AI возможности",
                content="""
                • **Bert-Nebulon** - Анализ семантики и контента<br>
                • **Grok** - Оценка цитирования в AI-поиске<br>
                • **DeepSeek** - Рекомендации по оптимизации<br>
                • **Многопоточный анализ** - Параллельная обработка<br>
                • **Глубокий анализ** - Сравнение с конкурентами
                """,
                class_name="modern-card-elevated"
            ), unsafe_allow_html=True)
        
        # Преимущества регистрации
        st.markdown('<br>', unsafe_allow_html=True)
        st.markdown(modern_card(
            title="🌟 Почему стоит зарегистрироваться?",
            content="""
            🔒 **Безопасность** - Ваши данные под защитой<br>
            📊 **Аналитика** - Детальная статистика ваших анализов<br>
            💾 **Сохранение** - История всех ваших исследований<br>
            🎯 **Персонализация** - Настройки под ваши задачи<br>
            🚀 **Приоритет** - Быстрая обработка запросов
            """,
            class_name="modern-card"
        ), unsafe_allow_html=True)

def show_login_form():
    """Отображает форму входа"""
    
    st.markdown(modern_card(
        title="🔐 Вход в систему",
        content="Введите ваши учетные данные для доступа",
        class_name="modern-form"
    ), unsafe_allow_html=True)
    
    # Отладочная информация
    if st.checkbox("🐛 Показать отладку"):
        st.write("Session state:", list(st.session_state.keys()))
        st.write("User:", st.session_state.get('user'))
        st.write("Skip auth:", st.session_state.get('skip_auth'))
    
    with st.form("login_form", clear_on_submit=False):
        # Username
        st.markdown('<label class="modern-label">Имя пользователя</label>', unsafe_allow_html=True)
        username = st.text_input(
            "username",
            placeholder="Введите имя пользователя",
            label_visibility="collapsed"
        )
        
        # Password
        st.markdown('<label class="modern-label">Пароль</label>', unsafe_allow_html=True)
        password = st.text_input(
            "password",
            type="password",
            placeholder="Введите пароль",
            label_visibility="collapsed"
        )
        
        # Remember me
        remember_me = st.checkbox("Запомнить меня", value=True)
        
        # Submit button
        col_submit, col_guest = st.columns([3, 1])
        
        with col_submit:
            login_button = st.form_submit_button(
                "🚀 Войти в систему",
                type="primary",
                use_container_width=True
            )
        
        with col_guest:
            guest_button = st.form_submit_button(
                "👤",
                help="Войти как гость"
            )
        
        # Обработка входа
        if login_button:
            if not username or not password:
                st.markdown(modern_alert("Пожалуйста, заполните все поля", "error"), unsafe_allow_html=True)
                return
            
            auth_service = AuthService()
            
            try:
                success, message, user = auth_service.authenticate_user(username, password)
                if success and user:
                    st.session_state.user = user
                    st.session_state.login_time = datetime.now()
                    st.session_state.auth_tab = None
                    
                    # Загружаем историю пользователя
                    from modern_app import load_user_history
                    load_user_history(auth_service, username)
                    
                    st.markdown(modern_alert(f"Добро пожаловать, {user.username}!", "success"), unsafe_allow_html=True)
                    
                    # Перенаправляем на основное приложение
                    st.session_state.redirect_to_main = True
                    st.rerun()
                else:
                    st.markdown(modern_alert(message, "error"), unsafe_allow_html=True)
            except Exception as e:
                st.markdown(modern_alert(f"Ошибка входа: {str(e)}", "error"), unsafe_allow_html=True)
        
        # Обработка входа как гость
        if guest_button:
            st.session_state.user = None
            st.session_state.skip_auth = True
            st.session_state.redirect_to_main = True
            st.rerun()
    
    # Быстрый вход как гость
    st.markdown('<br>', unsafe_allow_html=True)
    st.markdown("""
    <div style="text-align: center;">
        <p style="color: var(--secondary-600); margin-bottom: 1rem;">или</p>
    </div>
    """, unsafe_allow_html=True)
    
    if st.button("👤 Продолжить как гость", type="secondary", use_container_width=True):
        st.session_state.user = None
        st.session_state.skip_auth = True
        st.session_state.redirect_to_main = True
        st.rerun()

def show_register_form():
    """Отображает форму регистрации"""
    
    st.markdown(modern_card(
        title="📝 Создание аккаунта",
        content="Зарегистрируйтесь для доступа ко всем функциям",
        class_name="modern-form"
    ), unsafe_allow_html=True)
    
    with st.form("register_form", clear_on_submit=False):
        # Username
        st.markdown('<label class="modern-label">Имя пользователя</label>', unsafe_allow_html=True)
        username = st.text_input(
            "reg_username",
            placeholder="Минимум 3 символа",
            label_visibility="collapsed"
        )
        
        # Email
        st.markdown('<label class="modern-label">Email</label>', unsafe_allow_html=True)
        email = st.text_input(
            "reg_email",
            placeholder="your@email.com",
            label_visibility="collapsed"
        )
        
        # Password
        st.markdown('<label class="modern-label">Пароль</label>', unsafe_allow_html=True)
        password = st.text_input(
            "reg_password",
            type="password",
            placeholder="Минимум 6 символов",
            label_visibility="collapsed"
        )
        
        # Confirm password
        st.markdown('<label class="modern-label">Подтвердите пароль</label>', unsafe_allow_html=True)
        confirm_password = st.text_input(
            "reg_confirm_password",
            type="password",
            placeholder="Повторите пароль",
            label_visibility="collapsed"
        )
        
        # Terms
        agree_terms = st.checkbox("Я согласен с условиями использования и политикой конфиденциальности")
        
        # Submit button
        register_button = st.form_submit_button(
            "🚀 Создать аккаунт",
            type="primary",
            use_container_width=True
        )
        
        # Обработка регистрации
        if register_button:
            # Валидация
            errors = []
            
            if not username or len(username) < AUTH_CONFIG['username_min_length']:
                errors.append(f"Имя пользователя должно содержать минимум {AUTH_CONFIG['username_min_length']} символа")
            
            if not email or '@' not in email:
                errors.append("Введите корректный email адрес")
            
            if not password or len(password) < AUTH_CONFIG['password_min_length']:
                errors.append(f"Пароль должен содержать минимум {AUTH_CONFIG['password_min_length']} символов")
            
            if password != confirm_password:
                errors.append("Пароли не совпадают")
            
            if not agree_terms:
                errors.append("Необходимо согласиться с условиями использования")
            
            if errors:
                error_message = "<br>".join([f"• {error}" for error in errors])
                st.markdown(modern_alert(error_message, "error"), unsafe_allow_html=True)
                return
            
            # Попытка регистрации
            auth_service = AuthService()
            
            try:
                success, message = auth_service.register_user(username, email, password)
                if success:
                    st.markdown(modern_alert("Регистрация прошла успешно! Теперь вы можете войти в систему.", "success"), unsafe_allow_html=True)
                    
                    # Переключение на таб входа
                    st.session_state.auth_tab = 'login'
                    st.rerun()
                else:
                    st.markdown(modern_alert(message, "error"), unsafe_allow_html=True)
            except Exception as e:
                st.markdown(modern_alert(f"Ошибка регистрации: {str(e)}", "error"), unsafe_allow_html=True)
    
    # Возврат к входу
    st.markdown('<br>', unsafe_allow_html=True)
    st.markdown("""
    <div style="text-align: center;">
        <p style="color: var(--secondary-600); margin-bottom: 1rem;">Уже есть аккаунт?</p>
    </div>
    """, unsafe_allow_html=True)
    
    if st.button("🔐 Вернуться ко входу", type="secondary", use_container_width=True):
        st.session_state.auth_tab = 'login'
        st.rerun()

def main():
    """Основная функция страницы входа"""
    
    # Настройка страницы
    st.set_page_config(
        page_title="GEO Analyzer Pro - Вход",
        page_icon="🔍",
        layout="wide",
        initial_sidebar_state="collapsed"
    )
    
    # Применяем стили
    apply_modern_styles()
    
    # Проверяем, нужно ли перенаправить на основное приложение
    if st.session_state.get('redirect_to_main'):
        st.session_state.redirect_to_main = False
        # Показываем основное приложение на этой же странице
        from modern_app import main as main_app
        main_app()
        return
    
    # Проверяем, нужно ли вернуться на страницу входа
    if st.session_state.get('redirect_to_login'):
        st.session_state.redirect_to_login = False
        # Сбрасываем состояния пользователя
        st.session_state.pop('user', None)
        st.session_state.pop('skip_auth', None)
        st.session_state.pop('login_time', None)
        st.session_state.analysis_history = []
    
    # Проверяем, не авторизован ли уже пользователь
    if st.session_state.get('user') or st.session_state.get('skip_auth'):
        st.session_state.redirect_to_main = True
        st.rerun()
        return
    
    show_entry_page()

if __name__ == "__main__":
    main()
