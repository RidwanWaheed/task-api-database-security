import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.config.database import db_config
from app.utils.logger import logger

def test_pools():
    """Test all connection pools"""
    
    logger.info("=" * 60)
    logger.info("TESTING DATABASE CONNECTION POOLS")
    logger.info("=" * 60 + "\n")
    
    # Initialize pools
    db_config.initialize_pools()
    
    # Test each pool
    pools = [
        ("READ_POOL", db_config.read_pool, "SELECT id, title FROM tasks LIMIT 3"),
        ("WRITE_POOL", db_config.write_pool, "SELECT id, title FROM tasks LIMIT 3"),
        ("DELETE_POOL", db_config.delete_pool, "SELECT id, title FROM tasks LIMIT 3")
    ]
    
    for pool_name, pool_obj, test_query in pools:
        logger.info(f"\n{'=' * 60}")
        logger.info(f"Testing {pool_name}")
        logger.info(f"{'=' * 60}")
        
        conn = None
        try:
            conn = pool_obj.getconn()
            cursor = conn.cursor()
            
            # Execute test query
            cursor.execute(test_query)
            results = cursor.fetchall()
            
            logger.info(f"Query successful! Retrieved {len(results)} rows")
            for row in results:
                logger.info(f"   - Task {row[0]}: {row[1]}")
            
            cursor.close()
            
        except Exception as e:
            logger.error(f"{pool_name} test failed: {str(e)}")
        finally:
            if conn:
                pool_obj.putconn(conn)
    
    # Close pools
    logger.info(f"\n{'=' * 60}")
    db_config.close_pools()
    logger.info("=" * 60)

if __name__ == "__main__":
    test_pools()