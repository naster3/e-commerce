# MIT License - Shopping Cart Service
"""
Blueprint para health check.
"""
from datetime import datetime, UTC

from flask import Blueprint, jsonify

health_bp = Blueprint('health', __name__)


@health_bp.route('/health', methods=['GET'])
def health_check():
    """
    Health check endpoint
    ---
    get:
      summary: Health check
      description: Verifica el estado del servicio
      responses:
        200:
          description: Servicio saludable
          content:
            application/json:
              schema:
                type: object
                properties:
                  status:
                    type: string
                    example: healthy
                  version:
                    type: string
                    example: 1.0.0
                  timestamp:
                    type: string
                    format: date-time
    """
    return jsonify({
        'status': 'healthy',
        'version': '1.0.0',
        'timestamp': datetime.now(UTC).isoformat()
    }), 200
