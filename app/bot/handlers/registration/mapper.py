from app.core.enums.user import UserLanguage
from app.core.enums.reference import LanguageDB


BTN_TO_LANG_MAP = {
    UserLanguage.RU: LanguageDB.RU,
    UserLanguage.EN: LanguageDB.EN
}


LANG_CODE_MAP = {i.value: i.name.lower() for i in UserLanguage}
