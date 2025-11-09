import os
from dotenv import load_dotenv
import psycopg2
from psycopg2 import pool
from app.utils.logger import logger, log_error

# Load environment variables
load_dotenv()

class DatabaseConfig:
    """Database configuration and connection pools"""
    
    def __init__(self):
        # Database settings
        self.host = os.getenv('DB_HOST', 'localhost')
        self.port = os.getenv('DB_PORT', '5432')
        self.database = os.getenv('DB_NAME', 'taskdb')
        self.ssl_mode = os.getenv('DB_SSL_MODE', 'require')
        
        # Connection pools
        self.read_pool = None
        self.write_pool = None
        self.delete_pool = None
        
    def _create_pool(self, pool_name: str, user: str, password: str, min_conn: int, max_conn: int):
        """Create a connection pool with SSL"""
        try:
            connection_pool = pool.ThreadedConnectionPool(
                minconn=min_conn,
                maxconn=max_conn,
                host=self.host,
                port=self.port,
                database=self.database,
                user=user,
                password=password,
                sslmode=self.ssl_mode
            )
            
            logger.info(f"Created {pool_name} pool (user: {user}, min: {min_conn}, max: {max_conn}, SSL: {self.ssl_mode})")
            
            # Test connection and verify SSL
            self._verify_pool_connection(connection_pool, pool_name, user)
            
            return connection_pool
            
        except Exception as e:
            log_error(f"Creating {pool_name} pool", e)
            raise
    
    def _verify_pool_connection(self, connection_pool, pool_name: str, user: str):
        """Verify pool connection and check SSL status"""
        conn = None
        try:
            conn = connection_pool.getconn()
            cursor = conn.cursor()
            
            # Check SSL status
            cursor.execute("SELECT ssl.ssl, ssl.version FROM pg_stat_ssl ssl JOIN pg_stat_activity act ON ssl.pid = act.pid WHERE act.pid = pg_backend_pid()")
            ssl_status = cursor.fetchone()
            
            if ssl_status:
                ssl_enabled, ssl_version = ssl_status
                if ssl_enabled:
                    logger.info(f"  🔒 SSL verification: ENABLED ({ssl_version})")
                else:
                    logger.warning(f"  ⚠️  SSL verification: DISABLED (expected ENABLED!)")
            
            # Verify user
            cursor.execute("SELECT current_user")
            current_user = cursor.fetchone()[0]
            logger.info(f"Connected as: {current_user}")
            
            if current_user != user:
                logger.warning(f"  ⚠️  Expected user '{user}' but got '{current_user}'")
            
            cursor.close()
            
        except Exception as e:
            log_error(f"Verifying {pool_name} pool", e)
        finally:
            if conn:
                connection_pool.putconn(conn)
    
    def initialize_pools(self):
        """Initialize all connection pools"""
        logger.info("Initializing database connection pools...")
        
        try:
            # Read Pool
            self.read_pool = self._create_pool(
                pool_name="READ_POOL",
                user=os.getenv('DB_READ_USER'),
                password=os.getenv('DB_READ_PASSWORD'),
                min_conn=int(os.getenv('DB_READ_POOL_MIN', 5)),
                max_conn=int(os.getenv('DB_READ_POOL_MAX', 20))
            )
            
            # Write Pool
            self.write_pool = self._create_pool(
                pool_name="WRITE_POOL",
                user=os.getenv('DB_WRITE_USER'),
                password=os.getenv('DB_WRITE_PASSWORD'),
                min_conn=int(os.getenv('DB_WRITE_POOL_MIN', 2)),
                max_conn=int(os.getenv('DB_WRITE_POOL_MAX', 10))
            )
            
            # Delete Pool
            self.delete_pool = self._create_pool(
                pool_name="DELETE_POOL",
                user=os.getenv('DB_DELETE_USER'),
                password=os.getenv('DB_DELETE_PASSWORD'),
                min_conn=int(os.getenv('DB_DELETE_POOL_MIN', 0)),
                max_conn=int(os.getenv('DB_DELETE_POOL_MAX', 5))
            )
            
            logger.info("All connection pools initialized successfully!\n")
            
        except Exception as e:
            log_error("Initializing pools", e)
            raise
    
    def close_pools(self):
        """Close all connection pools"""
        logger.info("Closing all connection pools...")
        
        if self.read_pool:
            self.read_pool.closeall()
        if self.write_pool:
            self.write_pool.closeall()
        if self.delete_pool:
            self.delete_pool.closeall()
        
        logger.info("All pools closed.")

# Global database config instance
db_config = DatabaseConfig()