def get_button_command_map(i18n):
    button_command_mapper = {
        "/next": i18n.get("buttons.active_chat.next.title"),
        "/stop": i18n.get("buttons.active_chat.stop.title"),
        "/profile": i18n.get("buttons.active_chat.profile.title")
    }
    return button_command_mapper
