"""
WSGI entry point para servidores de producción (gunicorn, etc.)
"""
from app import create_app

app = create_app()

if __name__ == '__main__':
    app.run()
