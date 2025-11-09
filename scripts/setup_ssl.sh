#!/bin/sh
# ============================================================
# SSL/TLS Setup Script for PostgreSQL
# Generates self-signed certificates and configures PostgreSQL
# ============================================================

echo "🔐 Setting up SSL/TLS for PostgreSQL..."

# Install OpenSSL (Alpine Linux)
apk add --no-cache openssl

# Navigate to data directory
DATA_DIR="/var/lib/postgresql/data"
cd "$DATA_DIR" || exit 1

# Generate self-signed certificate (valid for 365 days)
openssl req -x509 -newkey rsa:4096 -nodes \
    -keyout "$DATA_DIR/server.key" \
    -out "$DATA_DIR/server.crt" \
    -days 365 \
    -subj "/CN=localhost"

# Verify files were created
if [ ! -f "$DATA_DIR/server.key" ] || [ ! -f "$DATA_DIR/server.crt" ]; then
    echo "Error: SSL certificate files not created"
    exit 1
fi

# Set proper permissions
chmod 600 "$DATA_DIR/server.key"
chmod 644 "$DATA_DIR/server.crt"
chown postgres:postgres "$DATA_DIR/server.key" "$DATA_DIR/server.crt"

# Configure PostgreSQL for SSL
cat >> "$DATA_DIR/postgresql.conf" <<EOF
# SSL Configuration
ssl = on
ssl_cert_file = 'server.crt'
ssl_key_file = 'server.key'
EOF

echo "SSL/TLS setup complete!"
echo "   - Certificate: server.crt (RSA 4096-bit)"
echo "   - Private key: server.key"
echo "   - SSL enabled in postgresql.conf"