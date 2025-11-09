from typing import Optional, List, Tuple
from psycopg2.extras import RealDictCursor
from app.utils.logger import logger, log_query, log_error
import time

class TaskQueries:
    """All database queries for tasks - using parameterized queries for security"""
    
    @staticmethod
    def get_tasks(
        conn, 
        pool_name: str,
        page: int = 1, 
        page_size: int = 10, 
        status: Optional[str] = None
    ) -> Tuple[List[dict], int]:
        """
        Get paginated list of tasks
        Returns: (tasks, total_count)
        """
        cursor = None
        try:
            offset = (page - 1) * page_size
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            
            # Build query with optional status filter
            if status:
                query = """
                    SELECT id, title, description, status, priority, created_at, updated_at 
                    FROM tasks 
                    WHERE status = %s 
                    ORDER BY priority DESC, created_at DESC 
                    LIMIT %s OFFSET %s
                """
                count_query = "SELECT COUNT(*) FROM tasks WHERE status = %s"
                
                start_time = time.time()
                cursor.execute(query, (status, page_size, offset))
                tasks = cursor.fetchall()
                duration = (time.time() - start_time) * 1000
                
                log_query(pool_name, "tasks_reader", query, duration, len(tasks), True)
                
                cursor.execute(count_query, (status,))
            else:
                query = """
                    SELECT id, title, description, status, priority, created_at, updated_at 
                    FROM tasks 
                    ORDER BY priority DESC, created_at DESC 
                    LIMIT %s OFFSET %s
                """
                count_query = "SELECT COUNT(*) FROM tasks"
                
                start_time = time.time()
                cursor.execute(query, (page_size, offset))
                tasks = cursor.fetchall()
                duration = (time.time() - start_time) * 1000
                
                log_query(pool_name, "tasks_reader", query, duration, len(tasks), True)
                
                cursor.execute(count_query)
            
            total = cursor.fetchone()['count']
            
            return [dict(task) for task in tasks], total
            
        except Exception as e:
            log_error("get_tasks", e)
            raise
        finally:
            if cursor:
                cursor.close()
    
    @staticmethod
    def get_task_by_id(conn, pool_name: str, task_id: int) -> Optional[dict]:
        """Get a single task by ID"""
        cursor = None
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            query = """
                SELECT id, title, description, status, priority, created_at, updated_at 
                FROM tasks 
                WHERE id = %s
            """
            
            start_time = time.time()
            cursor.execute(query, (task_id,))
            task = cursor.fetchone()
            duration = (time.time() - start_time) * 1000
            
            log_query(pool_name, "tasks_reader", query, duration, 1 if task else 0, True)
            
            return dict(task) if task else None
            
        except Exception as e:
            log_error("get_task_by_id", e)
            raise
        finally:
            if cursor:
                cursor.close()
    
    @staticmethod
    def create_task(conn, pool_name: str, title: str, description: Optional[str], 
                   status: str, priority: int) -> dict:
        """Create a new task"""
        cursor = None
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            query = """
                INSERT INTO tasks (title, description, status, priority) 
                VALUES (%s, %s, %s, %s) 
                RETURNING id, title, description, status, priority, created_at, updated_at
            """
            
            start_time = time.time()
            cursor.execute(query, (title, description, status, priority))
            task = cursor.fetchone()
            conn.commit()
            duration = (time.time() - start_time) * 1000
            
            log_query(pool_name, "tasks_writer", query, duration, 1, True)
            
            return dict(task)
            
        except Exception as e:
            conn.rollback()
            log_error("create_task", e)
            raise
        finally:
            if cursor:
                cursor.close()
    
    @staticmethod
    def update_task(conn, pool_name: str, task_id: int, 
                   title: Optional[str] = None,
                   description: Optional[str] = None,
                   status: Optional[str] = None,
                   priority: Optional[int] = None) -> Optional[dict]:
        """Update a task (only provided fields)"""
        cursor = None
        try:
            # Build dynamic update query
            updates = []
            params = []
            
            if title is not None:
                updates.append("title = %s")
                params.append(title)
            if description is not None:
                updates.append("description = %s")
                params.append(description)
            if status is not None:
                updates.append("status = %s")
                params.append(status)
            if priority is not None:
                updates.append("priority = %s")
                params.append(priority)
            
            if not updates:
                # No fields to update
                return TaskQueries.get_task_by_id(conn, pool_name, task_id)
            
            updates.append("updated_at = CURRENT_TIMESTAMP")
            params.append(task_id)
            
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            query = f"""
                UPDATE tasks 
                SET {', '.join(updates)} 
                WHERE id = %s 
                RETURNING id, title, description, status, priority, created_at, updated_at
            """
            
            start_time = time.time()
            cursor.execute(query, params)
            task = cursor.fetchone()
            conn.commit()
            duration = (time.time() - start_time) * 1000
            
            log_query(pool_name, "tasks_writer", query, duration, 1 if task else 0, True)
            
            return dict(task) if task else None
            
        except Exception as e:
            conn.rollback()
            log_error("update_task", e)
            raise
        finally:
            if cursor:
                cursor.close()
    
    @staticmethod
    def delete_task(conn, pool_name: str, task_id: int) -> bool:
        """Delete a task by ID"""
        cursor = None
        try:
            cursor = conn.cursor()
            query = "DELETE FROM tasks WHERE id = %s"
            
            start_time = time.time()
            cursor.execute(query, (task_id,))
            deleted = cursor.rowcount > 0
            conn.commit()
            duration = (time.time() - start_time) * 1000
            
            log_query(pool_name, "tasks_deleter", query, duration, cursor.rowcount, True)
            
            return deleted
            
        except Exception as e:
            conn.rollback()
            log_error("delete_task", e)
            raise
        finally:
            if cursor:
                cursor.close()