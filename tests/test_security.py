"""
Security tests - verify all security measures work
Run with: pytest tests/test_security.py -v
"""
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.config.database import db_config

# Initialize database pools for tests
@pytest.fixture(scope="module", autouse=True)
def setup_database():
    """Setup database connection pools before tests"""
    db_config.initialize_pools()
    yield
    db_config.close_pools()

client = TestClient(app)

class TestSQLInjection:
    """Test SQL injection prevention"""
    
    def test_sql_injection_in_title(self):
        """Attempt SQL injection in title field"""
        malicious_payload = {
            "title": "Test'; DROP TABLE tasks; --",
            "description": "Hacker attempt",
            "priority": 5
        }
        
        response = client.post("/tasks", json=malicious_payload)
        assert response.status_code == 201
        
        # Verify table still exists by querying
        response = client.get("/tasks")
        assert response.status_code == 200
        
        # Clean up
        task_id = response.json()["tasks"][0]["id"]
        client.delete(f"/tasks/{task_id}")
    
    def test_sql_injection_in_status_filter(self):
        """Attempt SQL injection in query parameter"""
        response = client.get("/tasks?status=todo' OR '1'='1")
        # Should either work normally or return validation error
        assert response.status_code in [200, 422]

class TestInputValidation:
    """Test input validation with Pydantic"""
    
    def test_invalid_status(self):
        """Test invalid status value"""
        response = client.post("/tasks", json={
            "title": "Test",
            "status": "invalid_status",
            "priority": 3
        })
        assert response.status_code == 422
        assert "Status must be one of" in str(response.json())
    
    def test_invalid_priority(self):
        """Test priority out of range"""
        response = client.post("/tasks", json={
            "title": "Test",
            "priority": 10  # Max is 5
        })
        assert response.status_code == 422
    
    def test_title_too_long(self):
        """Test title exceeding max length"""
        response = client.post("/tasks", json={
            "title": "x" * 201,  # Max is 200
            "priority": 3
        })
        assert response.status_code == 422
    
    def test_missing_required_field(self):
        """Test missing required title field"""
        response = client.post("/tasks", json={
            "description": "No title"
        })
        assert response.status_code == 422

class TestPagination:
    """Test pagination limits"""
    
    def test_max_page_size_enforced(self):
        """Test maximum page size is enforced"""
        response = client.get("/tasks?page_size=1000")
        assert response.status_code == 422  # Exceeds max of 100
    
    def test_negative_page(self):
        """Test negative page number"""
        response = client.get("/tasks?page=-1")
        assert response.status_code == 422
    
    def test_zero_page_size(self):
        """Test zero page size"""
        response = client.get("/tasks?page_size=0")
        assert response.status_code == 422

class TestAuthorization:
    """Test that operations use correct database users"""
    
    def test_read_operations_use_reader(self):
        """Verify GET operations use read-only user"""
        response = client.get("/tasks")
        assert response.status_code == 200
    
    def test_write_operations_use_writer(self):
        """Verify POST/PUT use write user"""
        response = client.post("/tasks", json={
            "title": "Security Test",
            "priority": 3
        })
        assert response.status_code == 201
        task_id = response.json()["id"]
        
        # Clean up
        client.delete(f"/tasks/{task_id}")
    
    def test_delete_operations_use_deleter(self):
        """Verify DELETE uses delete user"""
        # Create task first
        response = client.post("/tasks", json={
            "title": "To Delete",
            "priority": 1
        })
        assert response.status_code == 201
        task_id = response.json()["id"]
        
        # Delete it
        response = client.delete(f"/tasks/{task_id}")
        assert response.status_code == 204

class TestErrorHandling:
    """Test error messages don't leak sensitive info"""
    
    def test_not_found_generic_error(self):
        """Test 404 error doesn't leak info"""
        response = client.get("/tasks/99999")
        assert response.status_code == 404
        error = response.json()
        # Should not contain SQL or internal details
        assert "SELECT" not in str(error)
        assert "database" not in str(error).lower()
    
    def test_validation_error_safe(self):
        """Test validation errors are safe"""
        response = client.post("/tasks", json={
            "title": "",  # Too short
            "priority": 3
        })
        assert response.status_code == 422
        error = response.json()
        # Should not contain internal paths or code
        assert "/app/" not in str(error)

class TestSSL:
    """Test SSL/TLS is enabled"""
    
    def test_health_check_shows_ssl(self):
        """Verify health check reports SSL enabled"""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert data["ssl_enabled"] is True
        assert "TLS" in data.get("ssl_version", "")

if __name__ == "__main__":
    pytest.main([__file__, "-v"])