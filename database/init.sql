-- Database Initialization Script for LinkedIn Outreach Automation
-- This script runs automatically when PostgreSQL container starts

-- Create database if not exists (handled by Docker)
-- CREATE DATABASE linkedin_outreach;

-- Enable extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Grant privileges
GRANT ALL PRIVILEGES ON DATABASE linkedin_outreach TO linkedin_user;

-- Create indexes for better performance (these will be created by SQLAlchemy, but including for reference)
-- The actual tables are created by SQLAlchemy models

-- Note: Tables are auto-created by SQLAlchemy Base.metadata.create_all()
-- This file is mainly for any custom SQL or extensions
