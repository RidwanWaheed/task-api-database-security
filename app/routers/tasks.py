from fastapi import APIRouter, HTTPException, Query
from typing import Optional
import math

from app.models.task import TaskCreate, TaskUpdate, TaskResponse, TaskList
from app.database.queries import TaskQueries
from app.config.database import db_config
from app.utils.logger import logger

router = APIRouter(prefix="/tasks", tags=["tasks"])

@router.get("", response_model=TaskList)
async def get_tasks(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    status: Optional[str] = Query(None, description="Filter by status")
):
    """
    Get paginated list of tasks
    - Uses READ pool (tasks_reader user)
    - Maximum 100 items per page
    """
    conn = None
    try:
        # Get connection from READ pool
        conn = db_config.read_pool.getconn()
        
        # Execute query
        tasks, total = TaskQueries.get_tasks(
            conn, 
            pool_name="READ_POOL",
            page=page, 
            page_size=page_size, 
            status=status
        )
        
        # Calculate pagination
        total_pages = math.ceil(total / page_size) if total > 0 else 0
        
        return TaskList(
            tasks=tasks,
            total=total,
            page=page,
            page_size=page_size,
            total_pages=total_pages
        )
        
    except Exception as e:
        logger.error(f"Error getting tasks: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to retrieve tasks")
    finally:
        if conn:
            db_config.read_pool.putconn(conn)

@router.get("/{task_id}", response_model=TaskResponse)
async def get_task(task_id: int):
    """
    Get a single task by ID
    - Uses READ pool (tasks_reader user)
    """
    conn = None
    try:
        conn = db_config.read_pool.getconn()
        
        task = TaskQueries.get_task_by_id(conn, "READ_POOL", task_id)
        
        if not task:
            raise HTTPException(status_code=404, detail=f"Task {task_id} not found")
        
        return task
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting task {task_id}: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to retrieve task")
    finally:
        if conn:
            db_config.read_pool.putconn(conn)

@router.post("", response_model=TaskResponse, status_code=201)
async def create_task(task: TaskCreate):
    """
    Create a new task
    - Uses WRITE pool (tasks_writer user)
    - Input validation via Pydantic
    """
    conn = None
    try:
        conn = db_config.write_pool.getconn()
        
        new_task = TaskQueries.create_task(
            conn,
            pool_name="WRITE_POOL",
            title=task.title,
            description=task.description,
            status=task.status,
            priority=task.priority
        )
        
        return new_task
        
    except Exception as e:
        logger.error(f"Error creating task: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to create task")
    finally:
        if conn:
            db_config.write_pool.putconn(conn)

@router.put("/{task_id}", response_model=TaskResponse)
async def update_task(task_id: int, task: TaskUpdate):
    """
    Update a task (partial updates supported)
    - Uses WRITE pool (tasks_writer user)
    - Only updates provided fields
    """
    conn = None
    try:
        conn = db_config.write_pool.getconn()
        
        updated_task = TaskQueries.update_task(
            conn,
            pool_name="WRITE_POOL",
            task_id=task_id,
            title=task.title,
            description=task.description,
            status=task.status,
            priority=task.priority
        )
        
        if not updated_task:
            raise HTTPException(status_code=404, detail=f"Task {task_id} not found")
        
        return updated_task
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating task {task_id}: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to update task")
    finally:
        if conn:
            db_config.write_pool.putconn(conn)

@router.delete("/{task_id}", status_code=204)
async def delete_task(task_id: int):
    """
    Delete a task
    - Uses DELETE pool (tasks_deleter user)
    """
    conn = None
    try:
        conn = db_config.delete_pool.getconn()
        
        deleted = TaskQueries.delete_task(conn, "DELETE_POOL", task_id)
        
        if not deleted:
            raise HTTPException(status_code=404, detail=f"Task {task_id} not found")
        
        return None  # 204 No Content
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting task {task_id}: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to delete task")
    finally:
        if conn:
            db_config.delete_pool.putconn(conn)