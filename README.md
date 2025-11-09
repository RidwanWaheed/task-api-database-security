# Task Management API - Database Security Demonstration

A practical implementation of database security fundamentals demonstrating user separation, SQL injection prevention, connection pooling, and encrypted database connections.

## Overview

This project implements core database security concepts in a production-style REST API. It serves as a hands-on demonstration of security principles taught in database engineering fundamentals, specifically focusing on protecting data at the database layer.

## Prerequisites

- Docker
- Docker Compose
- Git

## Setup Instructions

### Quick Start with Docker Compose

Clone the repository and navigate to the project directory:

```bash
git clone <repository-url>
cd task-api
```

Copy the environment template and configure your credentials:

```bash
cp .env.example .env
```

Edit the `.env` file and update all passwords. The file contains configuration for database connection, user credentials, connection pool settings, and SSL mode.

Start the application stack:

```bash
docker-compose up -d
```

Verify the deployment:

```bash
curl http://localhost:8000/health
```

The API will be available at `http://localhost:8000` with interactive documentation at `http://localhost:8000/docs`.

### Managing the Application

View application logs:

```bash
docker-compose logs -f api
```

Rebuild after code changes:

```bash
docker-compose up --build
```

Stop the containers:

```bash
docker-compose down
```

Stop and remove all data including database volumes:

```bash
docker-compose down -v
```

## Security Concepts Demonstrated

### User Separation and Least Privilege

The database implements three distinct users, each with minimal required permissions:

**tasks_reader** - Read-only access with SELECT permissions only. Used for all GET operations to ensure read operations cannot modify data.

**tasks_writer** - Write access with SELECT, INSERT, and UPDATE permissions. Used for POST and PUT operations. Notably excludes DELETE permission.

**tasks_deleter** - Delete access with SELECT and DELETE permissions only. Cannot create or modify records, only remove them.

This separation ensures that if one connection is compromised, the attacker's capabilities are limited to that user's specific permissions.

### SQL Injection Prevention

All database queries use parameterized statements with proper value escaping. User input is never concatenated directly into SQL strings. The database driver handles escaping special characters, preventing malicious SQL code from being executed.

### Connection Pooling Strategy

The application maintains three separate connection pools, one for each database user. Pool sizes are tuned based on expected operation frequency:

**Read Pool** maintains 5 to 20 connections for high-volume read operations.

**Write Pool** maintains 2 to 10 connections for moderate write traffic.

**Delete Pool** maintains 0 to 5 connections, as delete operations are infrequent.

This strategy provides both performance optimization and security isolation.

### Input Validation

All API inputs are validated before reaching the database layer. Field types, lengths, and business rules are enforced through data validation models. Invalid inputs are rejected with detailed error messages before any database interaction occurs.

### Pagination and Resource Limits

Query results are paginated with a maximum page size of 100 items. This prevents resource exhaustion attacks where an attacker might request millions of records to overwhelm the server or database.

### SSL/TLS Encryption

Production deployments support encrypted database connections using TLSv1.3. While disabled in local Docker development for simplicity, the application is configured to require encryption in production environments.

## Architecture

The application separates security concerns across layers:

**API Layer** handles authentication, input validation, and rate limiting.

**Connection Layer** manages separate connection pools per user role.

**Database Layer** enforces permissions at the user level and validates data constraints.

Each API endpoint is mapped to the appropriate connection pool based on the operation type. Read endpoints exclusively use the read pool, write endpoints use the write pool, and delete endpoints use the delete pool.

## Verification and Testing

The security implementation can be verified through several mechanisms:

**User Separation Verification** - Application logs show which database user handles each request. Create, read, update, and delete operations will show different users in the logs.

**SQL Injection Testing** - The test suite includes attempts to inject malicious SQL. All attempts are safely escaped and treated as literal string values.

**Input Validation Testing** - Invalid inputs such as out-of-range priorities or illegal status values are rejected before database interaction.

**Pagination Enforcement** - Requests exceeding the maximum page size are rejected with validation errors.

**Comprehensive Test Suite** - Automated tests verify SQL injection prevention, input validation, pagination limits, proper pool usage, and error handling.

### Running Tests

Execute the security test suite:

```bash
pytest tests/test_security.py -v
```

For Docker deployments:

```bash
docker-compose exec api pytest tests/test_security.py -v
```

### Manual Testing

View application logs to observe user separation:

```bash
docker-compose logs -f api
```

Test API endpoints:

```bash
# Health check
curl http://localhost:8000/health

# List tasks
curl http://localhost:8000/tasks

# Create a task
curl -X POST http://localhost:8000/tasks \
  -H "Content-Type: application/json" \
  -d '{"title": "Test Task", "priority": 5}'

# Test SQL injection prevention
curl -X POST http://localhost:8000/tasks \
  -H "Content-Type: application/json" \
  -d '{"title": "Test; DROP TABLE tasks;--", "priority": 5}'

# Test input validation
curl -X POST http://localhost:8000/tasks \
  -H "Content-Type: application/json" \
  -d '{"title": "Test", "priority": 10}'
```

Access the database directly:

```bash
docker-compose exec postgres psql -U postgres -d taskdb
```

## Deployment Configurations

### Local Development

The Docker Compose setup provides a complete local environment with database initialization, user creation, and sample data. SSL is disabled for development simplicity as all traffic remains on the local Docker network.

### Production Deployment

Production deployments should enable SSL/TLS encryption and use strong, unique passwords for all database users. Managed database services from cloud providers typically provide SSL configuration automatically.

Environment variables are used for all sensitive configuration, ensuring credentials are never committed to version control. An example configuration file provides templates while the actual environment file is git-ignored.

## Database Schema Design

The tasks table implements several security features at the schema level:

**Constraints** limit valid values for status and priority fields, providing defense in depth alongside application-level validation.

**Indexes** on commonly filtered columns prevent full table scans that could be exploited for performance-based attacks.

**Timestamps** on all records provide audit trails for created and modified data.

## Security Principles Applied

### Defense in Depth

Multiple security layers protect against threats. Input validation catches malicious data before it reaches the database. Parameterized queries prevent SQL injection. User permissions limit damage from compromised connections. Each layer provides independent protection.

### Principle of Least Privilege

Each database user has only the minimum permissions required for their specific function. No user has unnecessary privileges. This limits the potential impact of a security breach.

### Separation of Duties

Different operations use different database credentials. Read operations cannot modify data. Write operations cannot delete data. Delete operations cannot create data. This separation prevents single-point-of-failure scenarios.

### Secure by Default

The application requires explicit configuration for less secure options. SSL is the default expectation. Pagination limits are always enforced. Validation rules cannot be bypassed.

## Learning Outcomes

This implementation demonstrates:

How to properly separate database users by function and grant minimal required permissions.

Why parameterized queries are essential for preventing SQL injection attacks.

How connection pooling provides both performance benefits and security isolation.

When and how to implement SSL/TLS encryption for database connections.

The importance of input validation as a security layer independent of database constraints.

How pagination and rate limiting protect against resource exhaustion attacks.

## Production Readiness

While designed for educational purposes, this implementation follows production best practices:

All secrets are managed through environment variables.

Database initialization is automated and repeatable.

Health check endpoints enable monitoring and orchestration.

Comprehensive error handling prevents information leakage.

Connection pooling provides efficient resource utilization.

Docker containerization enables consistent deployments.

## Technologies

**FastAPI** provides the web framework with automatic API documentation.

**PostgreSQL 16** serves as the relational database with advanced security features.

**Pydantic** handles data validation using Python type annotations.

**psycopg2** provides the PostgreSQL database adapter with connection pooling.

**Docker and Docker Compose** enable containerized deployments.

**pytest** powers the security testing framework.

## Quick Start

```bash
docker-compose up -d
curl http://localhost:8000/health
```

## Conclusion

This project bridges the gap between database security theory and practical implementation. Each security concept is demonstrated with working code that can be tested, modified, and deployed. The implementation serves as a reference for building secure database-backed applications in production environments.
