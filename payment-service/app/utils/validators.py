"""
Utilidades de validación.
Funciones helper para validar datos.
"""
import re
from typing import Optional
from uuid import UUID


def validate_uuid(uuid_string: str) -> bool:
    """
    Valida que un string sea un UUID válido.
    
    Args:
        uuid_string: String a validar
        
    Returns:
        True si es un UUID válido
    """
    try:
        UUID(uuid_string)
        return True
    except (ValueError, AttributeError, TypeError):
        return False


def validate_email(email: str) -> bool:
    """
    Valida formato de email.
    
    Args:
        email: Email a validar
        
    Returns:
        True si el formato es válido
    """
    if not email:
        return False
    
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))


def validate_phone(phone: str) -> bool:
    """
    Valida formato de teléfono.
    Acepta formatos comunes internacionales.
    
    Args:
        phone: Teléfono a validar
        
    Returns:
        True si el formato es válido
    """
    if not phone:
        return False
    
    # Remover espacios y guiones
    clean_phone = phone.replace(" ", "").replace("-", "").replace("(", "").replace(")", "")
    
    # Validar que solo tenga dígitos y opcionalmente +
    pattern = r'^\+?[1-9]\d{1,14}$'
    return bool(re.match(pattern, clean_phone))


def validate_currency_code(currency: str) -> bool:
    """
    Valida código de moneda ISO 4217.
    
    Args:
        currency: Código de moneda (ej: USD, DOP, EUR)
        
    Returns:
        True si es válido
    """
    if not currency or len(currency) != 3:
        return False
    
    # Lista de códigos comunes
    valid_currencies = [
        "USD", "EUR", "GBP", "JPY", "CAD", "AUD", "CHF",
        "DOP", "MXN", "COP", "ARS", "BRL", "CLP", "PEN"
    ]
    
    return currency.upper() in valid_currencies


def validate_amount(amount: float, min_amount: float = 0.01, max_amount: float = 1000000.0) -> bool:
    """
    Valida que un monto esté dentro de límites razonables.
    
    Args:
        amount: Monto a validar
        min_amount: Monto mínimo permitido
        max_amount: Monto máximo permitido
        
    Returns:
        True si está dentro de los límites
    """
    try:
        amount_value = float(amount)
        return min_amount <= amount_value <= max_amount
    except (ValueError, TypeError):
        return False


def sanitize_string(text: Optional[str], max_length: int = 1000) -> Optional[str]:
    """
    Sanitiza un string removiendo caracteres peligrosos.
    
    Args:
        text: Texto a sanitizar
        max_length: Longitud máxima
        
    Returns:
        Texto sanitizado
    """
    if not text:
        return text
    
    # Remover caracteres de control
    sanitized = re.sub(r'[\x00-\x1f\x7f-\x9f]', '', text)
    
    # Limitar longitud
    if len(sanitized) > max_length:
        sanitized = sanitized[:max_length]
    
    return sanitized.strip()


def validate_card_number(card_number: str) -> bool:
    """
    Valida número de tarjeta usando el algoritmo de Luhn.
    NOTA: Solo para validación de formato, no para uso en producción
    con números de tarjeta reales.
    
    Args:
        card_number: Número de tarjeta
        
    Returns:
        True si pasa la validación de Luhn
    """
    if not card_number:
        return False
    
    # Remover espacios y guiones
    card_number = card_number.replace(" ", "").replace("-", "")
    
    # Validar que solo tenga dígitos
    if not card_number.isdigit():
        return False
    
    # Validar longitud (13-19 dígitos)
    if len(card_number) < 13 or len(card_number) > 19:
        return False
    
    # Algoritmo de Luhn
    def luhn_checksum(card_num):
        def digits_of(n):
            return [int(d) for d in str(n)]
        
        digits = digits_of(card_num)
        odd_digits = digits[-1::-2]
        even_digits = digits[-2::-2]
        checksum = sum(odd_digits)
        
        for d in even_digits:
            checksum += sum(digits_of(d * 2))
        
        return checksum % 10
    
    return luhn_checksum(card_number) == 0


def validate_cvv(cvv: str, card_type: str = "generic") -> bool:
    """
    Valida CVV de tarjeta.
    
    Args:
        cvv: CVV a validar
        card_type: Tipo de tarjeta (amex requiere 4 dígitos, otros 3)
        
    Returns:
        True si es válido
    """
    if not cvv or not cvv.isdigit():
        return False
    
    if card_type.lower() == "amex":
        return len(cvv) == 4
    else:
        return len(cvv) == 3


def validate_expiry_date(month: str, year: str) -> bool:
    """
    Valida fecha de expiración de tarjeta.
    
    Args:
        month: Mes (MM)
        year: Año (YY o YYYY)
        
    Returns:
        True si es válida y no está expirada
    """
    try:
        month_value = int(month)
        year_value = int(year)
        
        # Validar mes
        if month_value < 1 or month_value > 12:
            return False
        
        # Convertir año de 2 dígitos a 4
        if year_value < 100:
            year_value += 2000
        
        # Validar que no esté expirada
        from datetime import datetime
        now = datetime.now()
        
        if year_value < now.year:
            return False
        
        if year_value == now.year and month_value < now.month:
            return False
        
        return True
    
    except (ValueError, TypeError):
        return False
