from enum import Enum


class Locale(str, Enum):
    """Supported locales for i18n"""
    ES_DO = "es-DO"  # Spanish (Dominican Republic)
    ES_ES = "es-ES"  # Spanish (Spain)
    ES = "es"         # Spanish (generic)
    EN_US = "en-US"  # English (US)
    EN = "en"         # English (generic)
    
    @classmethod
    def from_string(cls, value: str) -> 'Locale':
        """Convert string to Locale enum with fallback"""
        if not value:
            return cls.EN
        
        value = value.strip()
        
        # Try exact match
        try:
            return cls(value)
        except ValueError:
            pass
        
        # Try language code only
        lang_code = value.split('-')[0].split('_')[0].lower()
        for locale in cls:
            if locale.value.lower().startswith(lang_code):
                return locale
        
        # Default fallback
        return cls.EN
    
    @property
    def language_code(self) -> str:
        """Get ISO 639-1 language code"""
        return self.value.split('-')[0].split('_')[0]
    
    def __str__(self) -> str:
        return self.value
