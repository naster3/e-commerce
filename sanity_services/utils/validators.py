"""
Validadores para requests
"""
from flask import Request
import re
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.http import parse_json_body

def validate_json(request: Request):
    """
    Valida que el request contenga JSON válido
    """
    if not request.is_json:
        raise ValueError("Content-Type debe ser application/json")

    data, error = parse_json_body(
        required=True,
        error_code="INVALID_JSON",
        invalid_json_message="Body JSON invalido o vacio",
        invalid_type_message="Body JSON debe ser un objeto",
        include_trace_id=False,
        request_obj=request,
    )
    if error:
        payload, _status_code = error
        raise ValueError(payload["message"])

    return data

def validate_doc_type(doc_type: str):
    """
    Valida que el tipo de documento sea válido
    """
    if not doc_type:
        raise ValueError("Tipo de documento es requerido")
    
    # Validar que solo contenga caracteres alfanuméricos y guiones
    if not re.match(r'^[a-zA-Z0-9_-]+$', doc_type):
        raise ValueError("Tipo de documento contiene caracteres inválidos")
    
    return True

def validate_required_fields(data: dict, required_fields: list):
    """
    Valida que los campos requeridos estén presentes
    """
    missing_fields = [field for field in required_fields if field not in data]
    
    if missing_fields:
        raise ValueError(f"Campos requeridos faltantes: {', '.join(missing_fields)}")
    
    return True
