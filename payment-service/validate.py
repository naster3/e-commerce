#!/usr/bin/env python3
"""
Script de validación para verificar que todas las dependencias
estén correctamente instaladas y funcionando.
"""
import sys
import importlib.metadata

def check_package_version(package_name: str, expected_version: str | None = None):
    """Verifica que un paquete esté instalado y opcionalmente su versión"""
    try:
        version = importlib.metadata.version(package_name)
        status = "✅"
        message = f"{package_name}=={version}"
        
        if expected_version and version != expected_version:
            status = "⚠️"
            message += f" (esperado: {expected_version})"
        
        print(f"{status} {message}")
        return True
    except importlib.metadata.PackageNotFoundError:
        print(f"❌ {package_name} - NO INSTALADO")
        return False

def test_database_import():
    """Verifica que psycopg3 esté correctamente instalado"""
    try:
        import psycopg
        print(f"✅ psycopg3 importado correctamente (version: {psycopg.__version__})")
        return True
    except ImportError as e:
        print(f"❌ Error importando psycopg3: {e}")
        return False

def test_sqlalchemy():
    """Verifica que SQLAlchemy pueda usar psycopg3"""
    try:
        from sqlalchemy import create_engine
        from sqlalchemy.pool import NullPool
        
        # Intentar crear un engine con psycopg3
        # Usamos una URL de prueba sin conectar realmente
        engine = create_engine(
            "postgresql+psycopg://user:pass@localhost/test",
            strategy='mock',
            executor=lambda *a, **kw: None
        )
        print("✅ SQLAlchemy puede usar psycopg3 como driver")
        return True
    except Exception as e:
        print(f"❌ Error configurando SQLAlchemy con psycopg3: {e}")
        return False

def test_pydantic():
    """Verifica que Pydantic 2.10 funcione correctamente"""
    try:
        from pydantic import BaseModel, Field
        
        class TestModel(BaseModel):
            name: str
            value: int = Field(gt=0)
        
        obj = TestModel(name="test", value=10)
        assert obj.name == "test"
        assert obj.value == 10
        
        print("✅ Pydantic 2.10 funcionando correctamente")
        return True
    except Exception as e:
        print(f"❌ Error con Pydantic: {e}")
        return False

def main():
    """Función principal de validación"""
    print("=" * 60)
    print("🔍 Validación de Dependencias - Payment Service")
    print("=" * 60)
    print()
    
    all_ok = True
    
    # Verificar paquetes críticos
    print("📦 Verificando paquetes instalados:")
    print("-" * 60)
    
    packages = [
        ("Flask", "3.0.0"),
        ("flask-cors", "4.0.0"),
        ("SQLAlchemy", "2.0.23"),
        ("psycopg", "3.2.12"),
        ("pydantic", "2.10.0"),
        ("stripe", "7.8.0"),
        ("PyJWT", "2.8.0"),
        ("requests", "2.31.0"),
        ("gunicorn", "21.2.0"),
        ("gevent", "24.10.1"),
        ("pytest", "7.4.3"),
    ]
    
    for package, version in packages:
        if not check_package_version(package, version):
            all_ok = False
    
    print()
    
    # Tests funcionales
    print("🧪 Verificando funcionalidad:")
    print("-" * 60)
    
    if not test_database_import():
        all_ok = False
    
    if not test_sqlalchemy():
        all_ok = False
    
    if not test_pydantic():
        all_ok = False
    
    print()
    
    # Resultado final
    print("=" * 60)
    if all_ok:
        print("✅ TODAS LAS VALIDACIONES PASARON")
        print("=" * 60)
        print()
        print("🚀 El sistema está listo para ejecutarse")
        print("   Ejecuta: python run.py")
        return 0
    else:
        print("❌ ALGUNAS VALIDACIONES FALLARON")
        print("=" * 60)
        print()
        print("🔧 Acciones sugeridas:")
        print("   1. Reinstalar dependencias: pip install -r requirements.txt")
        print("   2. Verificar versión de Python: python --version")
        print("   3. Ver guía de actualización: ACTUALIZACION.md")
        return 1

if __name__ == "__main__":
    sys.exit(main())
