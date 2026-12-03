from app.core.enums.user import UserLanguage


def get_system_map(i18n):
    system_topics = i18n.get("buttons.topics", only_title_reverse=True)
    system_search_gender = i18n.get("system.search_gender", only_title_reverse=True)
    system_gender = i18n.get("system.gender", only_title_reverse=True)
    system_languages = {i.value: i.name.lower() for i in UserLanguage}
    main_mapper = system_topics | system_search_gender | system_gender | system_languages
    return main_mapper
