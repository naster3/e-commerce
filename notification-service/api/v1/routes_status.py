from flask import Blueprint, jsonify
from sqlalchemy import text
from infrastructure.db.database import db
from infrastructure.cache.redis_client import redis_client
from datetime import datetime, UTC

bp = Blueprint('status', __name__, url_prefix='/api/v1')


@bp.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    checks = {
        'database': False,
        'redis': False,
        'timestamp': datetime.now(UTC).isoformat()
    }
    
    # Check database
    try:
        with db.get_session() as session:
            session.execute(text('SELECT 1'))
        checks['database'] = True
    except Exception as e:
        checks['database_error'] = str(e)
    
    # Check Redis
    try:
        checks['redis'] = redis_client.ping()
    except Exception as e:
        checks['redis_error'] = str(e)
    
    status_code = 200 if all([checks['database'], checks['redis']]) else 503
    
    return jsonify({
        'status': 'healthy' if status_code == 200 else 'unhealthy',
        'checks': checks
    }), status_code


@bp.route('/metrics', methods=['GET'])
def metrics():
    """Prometheus metrics endpoint"""
    # This is handled by PrometheusMetrics middleware
    return "Metrics are exposed via Prometheus exporter", 200
