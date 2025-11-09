#!/bin/bash
# ============================================================
# Database Initialization Wrapper
# This script sets environment variables before running SQL
# ============================================================

# Set passwords from environment variables for PostgreSQL
export PGOPTIONS="-c custom.reader_password=$DB_READ_PASSWORD -c custom.writer_password=$DB_WRITE_PASSWORD -c custom.deleter_password=$DB_DELETE_PASSWORD"

# Execute the SQL setup script
psql -U "$POSTGRES_USER" -f /docker-entrypoint-initdb.d/01_setup.sql