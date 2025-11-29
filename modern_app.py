"""
Современная версия GEO Analyzer Pro с полным редизайном
Сохраняет всю функциональность оригинального приложения
"""

import streamlit as st
import time
from datetime import datetime
from analyzer.enhanced_analyzer import EnhancedWebsiteAnalyzer
from analyzer.threaded_analyzer import ThreadedWebsiteAnalyzer, BatchAnalysisManager
from ui.modern_styles import apply_modern_styles
from ui.modern_auth import show_modern_auth_page, show_modern_user_profile, show_modern_auth_sidebar
from ui.modern_navigation import show_modern_navigation, show_modern_sidebar
from ui.modern_components import display_modern_results, show_modern_welcome, show_modern_comparison
from auth.service import AuthService
from config import setup_page_config, TEXT_CONTENT, STATUS_MESSAGES, AUTH_CONFIG, LLM_CONFIG

def check_session_timeout():
    """Проверка времени сессии"""
    if 'login_time' in st.session_state:
        session_duration = datetime.now() - st.session_state.login_time
        if session_duration.total_seconds() > AUTH_CONFIG['session_timeout']:
            st.session_state.pop('user', None)
            st.session_state.pop('login_time', None)
            st.session_state.analysis_history = []
            st.warning("Время сессии истекло. Пожалуйста, войдите снова.")
            return False
    return True

def reset_to_main_menu():
    """Сброс состояния приложения к главному меню"""
    st.session_state.current_analysis = None
    st.rerun()

def load_user_history(auth_service: AuthService, username: str):
    """Загрузка истории анализов пользователя с миграцией старых данных"""
    try:
        history = auth_service.get_user_analysis_history(username)
        # Мигрируем старые данные
        migrated_history = []
        for item in history:
            migrated_item = migrate_old_analysis_data(item)
            migrated_history.append(migrated_item)
        
        st.session_state.analysis_history = migrated_history
    except Exception as e:
        st.error(f"Ошибка загрузки истории: {e}")
        st.session_state.analysis_history = []

def save_current_analysis(auth_service: AuthService, username: str, analysis_data: dict):
    """Сохранение текущего анализа в историю пользователя"""
    try:
        # Сохраняем анализ в базу данных
        success = auth_service.save_user_analysis(username, analysis_data)
        if success:
            # Обновляем локальную историю
            if 'analysis_history' not in st.session_state:
                st.session_state.analysis_history = []
            st.session_state.analysis_history.append(analysis_data)
        return success
    except Exception as e:
        st.error(f"Ошибка сохранения анализа: {e}")
        return False

def migrate_old_analysis_data(analysis_data):
    """Миграция старых данных анализа для совместимости с новой структурой"""
    if 'security' not in analysis_data:
        analysis_data['security'] = {
            'https': {
                'enabled': analysis_data.get('basic_info', {}).get('is_https', False),
                'mixed_content': False
            },
            'headers': {
                'hsts': False,
                'x_frame_options': False,
                'x_content_type_options': False,
                'x_xss_protection': False,
                'content_security_policy': False,
                'referrer_policy': False
            }
        }
    
    if 'accessibility' not in analysis_data:
        analysis_data['accessibility'] = {
            'aria': {
                'labels': 0,
                'roles': 0,
                'describedby': 0
            },
            'semantic_html': {
                'header': 0,
                'footer': 0,
                'nav': 0,
                'main': 0,
                'article': 0,
                'section': 0,
                'aside': 0
            },
            'forms': {
                'total': 0,
                'with_labels': 0,
                'with_placeholders': 0
            }
        }
    
    if 'recommendations' not in analysis_data:
        from report.generators import generate_additional_recommendations
        recommendations_text = generate_additional_recommendations(analysis_data)
        analysis_data['recommendations'] = [rec[2:] for rec in recommendations_text.split('\n') if rec.startswith('• ')]
    
    # Миграция старых рекомендаций в новый формат
    if 'recommendations' in analysis_data and analysis_data['recommendations']:
        if isinstance(analysis_data['recommendations'][0], str):
            # Конвертируем старые строковые рекомендации в новый формат
            new_recommendations = []
            for rec_text in analysis_data['recommendations']:
                # Сопоставляем старые тексты с новыми ключами примеров
                example_mapping = {
                    'Добавить title тег': 'missing_title',
                    'Создать уникальный meta description': 'missing_description', 
                    'Увеличить объем текстового контента': 'low_content',
                    'Добавить alt-тексты': 'poor_alt_texts',
                    'Оптимизировать время загрузки': 'slow_loading',
                    'Уменьшить размер страницы': 'slow_loading'
                }
                
                rec_type = 'other'
                example_key = None
                
                for key_pattern, ex_key in example_mapping.items():
                    if key_pattern in rec_text:
                        example_key = ex_key
                        break
                
                new_recommendations.append({
                    'text': rec_text,
                    'type': rec_type,
                    'example_key': example_key
                })
            
            analysis_data['recommendations'] = new_recommendations
    
    return analysis_data

def _handle_batch_analysis(url, max_threads, enable_llm, use_selenium, enable_deep_analysis, auth_service):
    """Обработка пакетного анализа нескольких URL"""
    try:
        # Разделяем URL по запятым или переносам строк
        urls = [u.strip() for u in url.split(',') if u.strip()]
        
        if not urls:
            st.error("Не указаны URL для пакетного анализа")
            return
        
        st.info(f"Запуск пакетного анализа {len(urls)} URL...")
        
        # Создаем менеджер пакетного анализа
        batch_manager = BatchAnalysisManager(max_concurrent_analyses=max_threads)
        
        # Конфигурация анализа
        analysis_config = {
            'enable_llm_analysis': enable_llm,
            'enable_deep_analysis': enable_deep_analysis,
            'use_selenium': use_selenium
        }
        
        # Запускаем пакетный анализ
        batch_id = batch_manager.start_batch_analysis(urls, analysis_config)
        
        # Отображаем прогресс
        progress_bar = st.progress(0)
        status_text = st.empty()
        results_container = st.empty()
        
        # Мониторим прогресс
        while True:
            status = batch_manager.get_batch_status(batch_id)
            
            if status['status'] == 'completed':
                progress_bar.progress(100)
                status_text.success("Пакетный анализ завершен!")
                
                # Показываем результаты
                results = batch_manager.get_batch_results(batch_id)
                successful = status['successful_analyses']
                failed = status['total_urls'] - successful
                
                with results_container.container():
                    st.success(f"Результаты: {successful} успешно, {failed} с ошибками")
                    
                    # Сохраняем результаты в историю
                    for url, result in results.items():
                        if 'error' not in result:
                            result = migrate_old_analysis_data(result)
                            if st.session_state.user:
                                save_current_analysis(auth_service, st.session_state.user.username, result)
                            else:
                                if 'analysis_history' not in st.session_state:
                                    st.session_state.analysis_history = []
                                st.session_state.analysis_history.append(result)
                
                break
                
            elif status['status'] == 'running':
                # Обновляем прогресс
                progress_data = status.get('progress')
                if progress_data:
                    progress = progress_data.get('percentage', 0)
                    progress_bar.progress(progress)
                    status_text.text(f"{progress_data.get('message', 'Анализируется...')} ({progress}%)")
                else:
                    # Fallback прогресс
                    progress = min(90, len(status.get('completed_urls', [])) / len(urls) * 100)
                    progress_bar.progress(int(progress))
                    status_text.text(f"Анализируется... {int(progress)}%")
                
            elif status['status'] == 'cancelled':
                progress_bar.progress(0)
                status_text.error("Пакетный анализ отменен")
                break
                
            elif 'error' in status:
                progress_bar.progress(0)
                status_text.error(f"Ошибка: {status['error']}")
                break
            
            time.sleep(1)  # Пауза между проверками
            
    except Exception as e:
        st.error(f"Ошибка пакетного анализа: {str(e)}")

def perform_analysis(url, use_selenium, enable_llm, enable_deep_analysis, use_threaded, max_threads):
    """Выполняет анализ сайта с выбранными настройками"""
    
    with st.spinner(STATUS_MESSAGES['analyzing']):
        try:
            # Выбираем анализатор в зависимости от настроек многопоточности
            if use_threaded:
                # Используем многопоточный анализатор
                threaded_analyzer = ThreadedWebsiteAnalyzer(
                    max_workers=max_threads,
                    enable_llm_analysis=enable_llm,
                    enable_deep_analysis=enable_deep_analysis
                )
                
                # Функция для обновления прогресса
                def update_progress(progress_data):
                    if 'step' in progress_data:
                        st.session_state.analysis_progress = progress_data
                    elif 'completed_count' in progress_data:
                        st.session_state.analysis_progress = {
                            'step': 'parallel_analysis',
                            'percentage': int((progress_data['completed_count'] / progress_data['total_count']) * 100),
                            'message': f"Анализировано {progress_data['completed_count']} из {progress_data['total_count']} URL",
                            'timestamp': datetime.now().isoformat()
                        }
                
                # Выполняем анализ с отслеживанием прогресса
                if enable_deep_analysis:
                    result = threaded_analyzer.deep_analyze_with_competitors_threaded(url, max_competitors=3)
                else:
                    result = threaded_analyzer.analyze_with_progress(
                        url, 
                        use_selenium=use_selenium,
                        enable_deep_analysis=enable_deep_analysis,
                        progress_callback=update_progress
                    )
            else:
                # Используем обычный анализатор
                analyzer = EnhancedWebsiteAnalyzer(
                    use_selenium=use_selenium,
                    enable_llm_analysis=enable_llm,
                    enable_deep_analysis=enable_deep_analysis
                )
                
                # Выполняем анализ в зависимости от настроек
                if enable_deep_analysis:
                    result = analyzer.deep_analyze_with_competitors(url, max_competitors=3)
                else:
                    result = analyzer.analyze_url(url)
            
            if result:
                # Мигрируем данные если нужно
                result = migrate_old_analysis_data(result)
                
                # Добавляем информацию о методе анализа
                result['analysis_method'] = 'threaded' if use_threaded else 'standard'
                if use_threaded:
                    result['thread_count'] = max_threads
                
                return result
            else:
                return None
                
        except Exception as e:
            st.error(f"Ошибка при анализе: {str(e)}")
            st.info("Попробуйте использовать расширенный анализ для сайтов с JavaScript")
            return None

def main():
    """Основная функция приложения с современным дизайном"""
    
    # Применяем стили (page_config уже настроен в entry_page.py)
    apply_modern_styles()
    
    # Проверяем, нужно ли вернуться на страницу входа
    if st.session_state.get('redirect_to_login'):
        st.session_state.redirect_to_login = False
        # Показываем страницу входа на этой же странице
        from entry_page import show_entry_page
        show_entry_page()
        return
    
    # Инициализация сервиса аутентификации
    auth_service = AuthService()
    st.session_state.auth_service = auth_service
    
    # Инициализация session state
    if 'analysis_history' not in st.session_state:
        st.session_state.analysis_history = []
    if 'current_analysis' not in st.session_state:
        st.session_state.current_analysis = None
    if 'show_register' not in st.session_state:
        st.session_state.show_register = False
    if 'show_profile' not in st.session_state:
        st.session_state.show_profile = False
    if 'show_stats' not in st.session_state:
        st.session_state.show_stats = False
    if 'show_sample' not in st.session_state:
        st.session_state.show_sample = False
    if 'show_comparison' not in st.session_state:
        st.session_state.show_comparison = False
    if 'enable_llm_analysis' not in st.session_state:
        st.session_state.enable_llm_analysis = LLM_CONFIG['enabled']
    if 'use_threaded_analysis' not in st.session_state:
        st.session_state.use_threaded_analysis = True
    if 'analysis_progress' not in st.session_state:
        st.session_state.analysis_progress = None
    if 'batch_analysis_active' not in st.session_state:
        st.session_state.batch_analysis_active = False
    if 'batch_analysis_urls' not in st.session_state:
        st.session_state.batch_analysis_urls = []
    if 'current_page' not in st.session_state:
        st.session_state.current_page = 'analyze'
    
    # Проверка времени сессии
    check_session_timeout()
    
    # Показываем заголовок с профилем пользователя
    from ui.header_components import show_page_header
    show_page_header()
    
    # Основной layout с боковой панелью и контентом
    col_sidebar, col_main = st.columns([1, 3])
    
    with col_sidebar:
        # Современная боковая панель (только для авторизованных пользователей)
        if st.session_state.user:
            show_modern_sidebar()
        else:
            # Информационная панель для гостей
            show_guest_sidebar()
    
    with col_main:
        # Показываем навигацию и контент
        show_modern_navigation()
        
        # Обработка анализа
        if st.session_state.current_page == 'analyze':
            handle_analysis_page(auth_service)
        elif st.session_state.current_page == 'compare':
            handle_comparison_page(auth_service)

def show_guest_sidebar():
    """Отображает боковую панель для гостей"""
    
    st.markdown(modern_card(
        title="👤 Гость",
        content="Вы используете ограниченную версию",
        class_name="modern-sidebar"
    ), unsafe_allow_html=True)
    
    st.markdown(modern_card(
        title="🚪 Войдите в систему",
        content="Для доступа ко всем функциям",
        class_name="modern-sidebar"
    ), unsafe_allow_html=True)
    
    if st.button("🔐 Войти", type="primary", use_container_width=True):
        st.session_state.redirect_to_login = True
        st.rerun()
    
    st.markdown('<br>', unsafe_allow_html=True)
    
    st.markdown(modern_card(
        title="🌟 Что вы получите?",
        content="""
        • Сохранение истории<br>
        • AI-анализ GEO<br>
        • Сравнение сайтов<br>
        • Персональные настройки
        """,
        class_name="modern-sidebar"
    ), unsafe_allow_html=True)
    
    if st.button("📝 Создать аккаунт", type="secondary", use_container_width=True):
        st.session_state.redirect_to_login = True
        st.rerun()

def handle_analysis_page(auth_service):
    """Обработка страницы анализа"""
    
    # Проверяем, есть ли URL для анализа
    analysis_url = st.session_state.get('analysis_url')
    compare_urls = st.session_state.get('compare_urls')
    
    if compare_urls and len(compare_urls) > 1:
        # Режим сравнения
        st.info(f"Сравнительный анализ {len(compare_urls)} сайтов")
        
        # Выполняем анализ для каждого сайта
        results = []
        for url in compare_urls:
            result = perform_analysis(
                url, 
                False,  # use_selenium
                True,   # enable_llm
                False,  # enable_deep_analysis
                True,   # use_threaded
                3       # max_threads
            )
            if result:
                results.append(result)
        
        if results:
            # Показываем результаты сравнения
            show_comparison_results(results)
        
        # Очищаем состояние
        st.session_state.pop('compare_urls', None)
        
    elif analysis_url:
        # Одиночный анализ
        config = st.session_state.get('analysis_config', {})
        
        result = perform_analysis(
            analysis_url,
            config.get('use_selenium', False),
            config.get('enable_llm', True),
            config.get('enable_deep_analysis', False),
            config.get('use_threaded', True),
            config.get('max_threads', 3)
        )
        
        if result:
            # Сохраняем анализ
            if st.session_state.user:
                save_current_analysis(auth_service, st.session_state.user.username, result)
            else:
                if 'analysis_history' not in st.session_state:
                    st.session_state.analysis_history = []
                st.session_state.analysis_history.append(result)
            
            st.session_state.current_analysis = result
            
            # Показываем успешное сообщение
            success_message = "Анализ завершен успешно!"
            if config.get('use_threaded', True):
                success_message += f" Использовано потоков: {config.get('max_threads', 3)}"
            if config.get('enable_llm', True):
                success_message += " | AI-анализ: Bert-Nebulon, Grok, DeepSeek"
            
            st.success(success_message)
            display_modern_results(result)
        
        # Очищаем состояние
        st.session_state.pop('analysis_url', None)
        st.session_state.pop('analysis_config', None)
        
    elif st.session_state.current_analysis:
        # Показываем последний анализ
        display_modern_results(st.session_state.current_analysis)
    
    else:
        # Показываем приветственное сообщение
        show_modern_welcome()

def handle_comparison_page(auth_service):
    """Обработка страницы сравнения"""
    show_modern_comparison()

def show_comparison_results(results):
    """Показывает результаты сравнения"""
    
    st.markdown('<h3 class="modern-header">Результаты сравнения</h3>', unsafe_allow_html=True)
    
    # Создаем таблицу сравнения
    comparison_data = []
    
    for result in results:
        # Безопасное получение данных с проверкой
        basic_info = result.get('basic_info', {})
        url = basic_info.get('url', 'Unknown URL')
        score = result.get('score', 0)
        response_time = basic_info.get('response_time', 0)
        page_size = result.get('performance', {}).get('page_size', 0) // 1024
        llm_score = result.get('llm_analysis', {}).get('overall_geo_score', 0)
        
        comparison_data.append({
            'URL': url,
            'Общая оценка': f"{score}/100",
            'GEO оценка': f"{llm_score}/100",
            'Время загрузки': f"{response_time}с",
            'Размер': f"{page_size}KB"
        })
    
    df = pd.DataFrame(comparison_data)
    st.dataframe(df, use_container_width=True)
    
    # График сравнения
    fig = go.Figure()
    
    # Добавляем общие оценки
    fig.add_trace(go.Bar(
        name='Общая оценка',
        x=[result.get('basic_info', {}).get('url', 'Unknown') for result in results],
        y=[result.get('score', 0) for result in results],
        marker_color='rgb(55, 83, 109)'
    ))
    
    # Добавляем GEO оценки
    fig.add_trace(go.Bar(
        name='GEO оценка',
        x=[result.get('basic_info', {}).get('url', 'Unknown') for result in results],
        y=[result.get('llm_analysis', {}).get('overall_geo_score', 0) for result in results],
        marker_color='rgb(255, 153, 51)'
    ))
    
    fig.update_layout(
        title='Сравнение сайтов',
        xaxis_title='Сайты',
        yaxis_title='Оценка',
        barmode='group',
        height=400
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Детальные результаты для каждого сайта
    for i, result in enumerate(results):
        url = result.get('basic_info', {}).get('url', f'Сайт {i+1}')
        with st.expander(f"🔍 {url}"):
            display_modern_results(result)

if __name__ == "__main__":
    main()
