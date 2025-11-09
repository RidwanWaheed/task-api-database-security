import logging
import sys
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='[%(asctime)s] %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)

def log_query(pool_name: str, user: str, query: str, duration_ms: float, rows: int = None, ssl_enabled: bool = None):
    """Log database query with details"""
    log_msg = f"""
    Query Executed:
      Pool: {pool_name}
      User: {user}
      SSL: {'ENABLED' if ssl_enabled else 'DISABLED'} ({ssl_enabled})
      Query: {query[:100]}{'...' if len(query) > 100 else ''}
      Duration: {duration_ms:.2f}ms
      Rows: {rows if rows is not None else 'N/A'}
    """
    logger.info(log_msg)

def log_pool_status(pool_name: str, active: int, idle: int, total: int):
    """Log connection pool status"""
    logger.info(f"Pool [{pool_name}] - Active: {active}, Idle: {idle}, Total: {total}")

def log_error(context: str, error: Exception):
    """Log error with context"""
    logger.error(f"Error in {context}: {str(error)}", exc_info=True)