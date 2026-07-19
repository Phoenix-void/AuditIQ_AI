# Supabase PostgreSQL Setup Guide

This document describes how to provision and configure PostgreSQL via Supabase for the AuditIQ backend.

## Local Development Setup

### Option 1: SQLite (Default)

For local development, the project uses SQLite by default:

```
DATABASE_URL=sqlite:///./auditiq.db
```

This requires no external setup and is suitable for development and testing.

### Option 2: Local PostgreSQL

For a more realistic development environment, you can use a local PostgreSQL instance:

```
DATABASE_URL=postgresql://postgres:password@localhost:5432/auditiq_dev
```

## Supabase Production Setup

### Step 1: Create a Supabase Project

1. Go to [supabase.com](https://supabase.com)
2. Sign in with your account
3. Click "New project"
4. Configure:
   - Project name: `auditiq-production`
   - Database password: (strong password)
   - Region: Choose closest to your users
   - Plan: Free tier is sufficient for development

### Step 2: Get Connection Details

After project creation, navigate to **Settings > Database** to find:

- **Connection string**: Copy the full connection URI
- **Host**: `db.supabase.co`
- **Port**: `5432`
- **Database**: `postgres`
- **Username**: `postgres`
- **Password**: Your project password

### Step 3: Configure Environment Variables

Update your `.env` file with the production values:

```bash
# Production PostgreSQL via Supabase
DATABASE_URL=postgresql://postgres:your-password@db.supabase.co:5432/postgres

# Supabase API keys (found in Settings > API)
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_ANON_KEY=your-anon-public-key
SUPABASE_SERVICE_ROLE_KEY=your-service-role-secret-key
```

### Step 4: Run Initial Migration

```bash
# Set the production database URL
export DATABASE_URL="postgresql://postgres:your-password@db.supabase.co:5432/postgres"

# Run migrations
python -m alembic upgrade head
```

## Database Configuration Options

### Connection Pooling

For production, consider using a connection pool. The SQLAlchemy engine handles this automatically, but you can tune it:

```python
# In app/db/base.py
engine = create_engine(
    settings.database_url,
    pool_size=20,
    max_overflow=30,
    pool_pre_ping=True,
)
```

### SSL Mode

Supabase requires SSL for all connections. The connection string should include:

```
DATABASE_URL=postgresql://postgres:password@host:5432/postgres?sslmode=require
```

## Supabase Storage Setup

### Create Storage Buckets

1. Navigate to **Storage** in the Supabase dashboard
2. Create a bucket named `uploads` for user file uploads
3. Set the bucket to **Private** for security
4. Configure Row-Level Security (RLS) policies

### Storage Bucket Configuration

The application uses two storage buckets:

- **`uploads`** (Private): For user-uploaded documents (PDF, DOCX, XLSX, images)
- **`public-assets`** (Public): For marketing and brand assets (Cloudinary CDN alternative)

### Storage Policies

Create the following policies in the SQL editor:

```sql
-- Allow authenticated users to upload files
create policy "Authenticated users can upload"
on storage.objects
for insert
with check (auth.role() = 'authenticated');

-- Allow users to read their own files
create policy "Users can read their own files"
on storage.objects
for select
using (auth.uid() = owner);

-- Allow service role to manage all files
create policy "Service role full access"
on storage.objects
for all
using (auth.role() = 'service_role')
with check (auth.role() = 'service_role');
```

### File Upload Validation

The application enforces the following validation rules:

- **Maximum file size**: 20MB per file
- **Allowed file types**: PDF, DOCX, XLSX, PNG, JPEG, TXT
- **Virus scanning**: Files are scanned before being written to storage
- **Content type validation**: File extension must match the declared content type

### Storage Configuration in Code

The storage configuration is managed in `app/storage.py`:

```python
from app.storage import (
    UPLOADS_BUCKET,
    PUBLIC_ASSETS_BUCKET,
    ALLOWED_FILE_EXTENSIONS,
    MAX_FILE_SIZE_BYTES,
    validate_file_type,
    validate_file_size,
)
```

## Environment-Specific Configuration

### Development (.env.development)

```bash
AUDITIQ_ENV=development
DATABASE_URL=sqlite:///./auditiq.db
SUPABASE_URL=https://your-dev-project.supabase.co
SUPABASE_ANON_KEY=dev-anon-key
SUPABASE_SERVICE_ROLE_KEY=dev-service-key
```

### Staging (.env.staging)

```bash
AUDITIQ_ENV=staging
DATABASE_URL=postgresql://postgres:password@db.staging.supabase.co:5432/postgres
SUPABASE_URL=https://your-staging-project.supabase.co
SUPABASE_ANON_KEY=staging-anon-key
SUPABASE_SERVICE_ROLE_KEY=staging-service-key
```

### Production (.env.production)

```bash
AUDITIQ_ENV=production
DATABASE_URL=postgresql://postgres:password@db.supabase.co:5432/postgres
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_ANON_KEY=prod-anon-key
SUPABASE_SERVICE_ROLE_KEY=prod-service-key
```

## Troubleshooting

### Connection Refused

If you get connection refused errors:
1. Check that the DATABASE_URL is correct
2. Verify your IP is allowed in Supabase settings (Settings > Network)
3. Ensure SSL mode is enabled

### Authentication Failed

If authentication fails:
1. Verify username and password
2. Check that the postgres user exists
3. Ensure you're using the correct database name

### Migration Errors

If migrations fail:
1. Ensure the database exists and is accessible
2. Check that the user has CREATE TABLE permissions
3. Verify the connection string format

## Security Best Practices

1. **Never commit .env files** to version control
2. **Use strong passwords** for database access
3. **Enable SSL** for all connections
4. **Restrict IP access** in Supabase settings
5. **Rotate credentials** regularly
6. **Use environment-specific** database instances