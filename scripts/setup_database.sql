-- ============================================================
-- Database Setup Script for Task API
-- ============================================================

-- Create the taskdb database
CREATE DATABASE taskdb;

-- Connect to taskdb
\c taskdb

-- ============================================================
-- CREATE USERS WITH PASSWORDS
-- NOTE: These passwords match what's in .env file
-- ============================================================

-- Read-only user
CREATE USER tasks_reader WITH PASSWORD 'reader_secure_2024!';

-- Write user  
CREATE USER tasks_writer WITH PASSWORD 'writer_secure_2024!';

-- Delete user
CREATE USER tasks_deleter WITH PASSWORD 'deleter_secure_2024!';

-- ============================================================
-- CREATE TASKS TABLE
-- ============================================================

CREATE TABLE IF NOT EXISTS tasks (
    id SERIAL PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    description TEXT,
    status VARCHAR(20) DEFAULT 'todo' CHECK (status IN ('todo', 'in_progress', 'done')),
    priority INTEGER DEFAULT 3 CHECK (priority >= 1 AND priority <= 5),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes for common queries
CREATE INDEX IF NOT EXISTS idx_tasks_status ON tasks(status);
CREATE INDEX IF NOT EXISTS idx_tasks_priority ON tasks(priority DESC);
CREATE INDEX IF NOT EXISTS idx_tasks_created_at ON tasks(created_at DESC);

-- ============================================================
-- GRANT PERMISSIONS
-- ============================================================

-- Grant connection rights to database
GRANT CONNECT ON DATABASE taskdb TO tasks_reader, tasks_writer, tasks_deleter;

-- Grant schema usage
GRANT USAGE ON SCHEMA public TO tasks_reader, tasks_writer, tasks_deleter;

-- Grant table-level permissions
GRANT SELECT ON tasks TO tasks_reader;
GRANT SELECT, INSERT, UPDATE ON tasks TO tasks_writer;
GRANT SELECT, DELETE ON tasks TO tasks_deleter;

-- Grant sequence permissions (needed for INSERT operations)
GRANT USAGE, SELECT ON SEQUENCE tasks_id_seq TO tasks_writer;

-- ============================================================
-- INSERT SAMPLE DATA
-- ============================================================

INSERT INTO tasks (title, description, status, priority) VALUES
    ('Setup PostgreSQL', 'Configure database with proper security', 'done', 5),
    ('Create database users', 'Set up reader, writer, deleter users', 'done', 5),
    ('Build FastAPI app', 'Implement CRUD endpoints with connection pools', 'done', 5),
    ('Write security tests', 'Comprehensive testing of security features', 'done', 4),
    ('Setup Docker Compose', 'Containerize the entire application', 'in_progress', 4),
    ('Deploy to production', 'Deploy containerized app', 'todo', 3)
ON CONFLICT DO NOTHING;

-- ============================================================
-- VERIFY SETUP
-- ============================================================

\echo 'Database setup complete!'
\echo 'Database: taskdb'
\echo 'Users: tasks_reader, tasks_writer, tasks_deleter'
\echo 'Sample tasks loaded'