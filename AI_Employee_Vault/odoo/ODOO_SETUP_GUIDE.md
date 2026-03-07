# Odoo Community Edition Setup Guide

> **Gold Tier Requirement: Self-hosted Odoo for Accounting Integration**

---

## 📋 Overview

This guide covers setting up Odoo Community Edition (v19+) locally for integration with your AI Employee via MCP server using Odoo's JSON-RPC APIs.

---

## 🏗️ Architecture

```
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────┐
│  AI Employee    │────▶│  Odoo MCP Server │────▶│  Odoo Community │
│  (Claude/Qwen)  │     │  (JSON-RPC)      │     │  (Local/Cloud)  │
└─────────────────┘     └──────────────────┘     └─────────────────┘
```

---

## 📦 Installation Options

### Option 1: Docker (Recommended for Development)

```bash
# Create docker-compose.yml
version: '3.8'
services:
  odoo:
    image: odoo:19.0
    container_name: odoo_community
    depends_on:
      - postgres
    ports:
      - "8069:8069"
    environment:
      - ODOO_DATABASE=odoo_db
      - ODOO_USER=admin
      - ODOO_PASSWORD=admin
    volumes:
      - odoo-data:/var/lib/odoo
      - ./odoo/addons:/mnt/extra-addons
    restart: unless-stopped

  postgres:
    image: postgres:15
    container_name: odoo_postgres
    environment:
      - POSTGRES_DB=postgres
      - POSTGRES_USER=odoo
      - POSTGRES_PASSWORD=odoo
    volumes:
      - postgres-data:/var/lib/postgresql/data
    restart: unless-stopped

volumes:
  odoo-data:
  postgres-data:
```

```bash
# Start Odoo
docker-compose up -d

# Access: http://localhost:8069
# Default credentials: admin / admin
```

### Option 2: Native Installation (Ubuntu/Debian)

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install PostgreSQL
sudo apt install postgresql postgresql-contrib -y

# Create Odoo user
sudo createuser -s odoo

# Install dependencies
sudo apt install git python3-pip build-essential wget nodejs npm \
    libxslt1-dev libzip-dev libldap2-dev libsasl2-dev libffi-dev libssl-dev \
    libxml2-dev libxslt1-dev -y

# Clone Odoo 19
git clone https://github.com/odoo/odoo.git --depth 1 --branch 19.0 /opt/odoo

# Create Odoo configuration
sudo mkdir -p /etc/odoo
sudo chown $USER:$USER /etc/odoo

cat > /etc/odoo/odoo.conf << EOF
[options]
admin_passwd = admin
db_host = localhost
db_port = 5432
db_user = odoo
db_password = odoo
data_dir = /var/lib/odoo
addons_path = /opt/odoo/addons
http_port = 8069
logfile = /var/log/odoo/odoo.log
log_level = info
EOF

# Create virtual environment
python3 -m venv /opt/odoo-venv
source /opt/odoo-venv/bin/activate

# Install Python dependencies
pip3 install -r /opt/odoo/requirements.txt

# Run Odoo
/opt/odoo-venv/bin/python3 /opt/odoo/odoo-bin -c /etc/odoo/odoo.conf
```

### Option 3: Cloud VM (For Production)

```bash
# Deploy on Oracle Cloud Free Tier / AWS / DigitalOcean

# 1. Create VM (minimum 2GB RAM, 2 vCPU)
# 2. Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# 3. Use Docker Compose setup (Option 1)
# 4. Configure firewall rules
sudo ufw allow 8069/tcp
sudo ufw allow 443/tcp  # For HTTPS

# 5. Setup HTTPS with Let's Encrypt
sudo apt install certbot -y
sudo certbot certonly --standalone -d your-domain.com
```

---

## 🔧 Initial Configuration

### 1. Create Database

```bash
# Via web interface: http://localhost:8069
# Master Password: admin (from config)
# Database Name: odoo_db
# Email: your@email.com
# Password: admin
```

### 2. Install Required Apps

After logging in:
1. Go to **Apps** menu
2. Search and install:
   - **Invoicing** (Accounting lite)
   - **Contacts**
   - **Sales** (optional)
   - **Purchase** (optional)

### 3. Configure Company Settings

1. Go to **Settings → Users & Companies → Companies**
2. Configure:
   - Company Name
   - Currency
   - Country
   - Chart of Accounts

### 4. Create API User

For security, create a dedicated API user:

1. Go to **Settings → Users & Companies → Users**
2. Create new user:
   - Name: AI Employee API
   - Email: api@yourcompany.com
   - Access Rights: Invoicing / Accounting (as needed)
3. Set password: `api_password_123` (save this!)

---

## 🔑 API Credentials

### JSON-RPC Authentication

Odoo uses JSON-RPC 2.0 for API access. You need:

| Parameter | Example | Description |
|-----------|---------|-------------|
| `url` | `http://localhost:8069` | Odoo instance URL |
| `db` | `odoo_db` | Database name |
| `username` | `api@yourcompany.com` | API user email |
| `password` | `api_password_123` | API user password |

### Test API Connection

```bash
# Test authentication
curl -X POST http://localhost:8069/web/session/authenticate \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "method": "call",
    "params": {
      "db": "odoo_db",
      "login": "api@yourcompany.com",
      "password": "api_password_123"
    },
    "id": 1
  }'
```

Expected response:
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": {
    "uid": 2,
    "session_id": "abc123...",
    "username": "api@yourcompany.com"
  }
}
```

---

## 📊 Odoo Models for AI Employee

### Key Models to Integrate

| Model | Purpose | Methods |
|-------|---------|---------|
| `account.move` | Invoices | create, read, search, write |
| `account.payment` | Payments | create, read, search |
| `res.partner` | Customers/Vendors | create, read, search |
| `account.journal` | Journals | read, search |
| `account.account` | Accounts | read, search |
| `sale.order` | Sales Orders | create, read, search |
| `purchase.order` | Purchase Orders | create, read, search |

### Example: Create Invoice

```json
{
  "jsonrpc": "2.0",
  "method": "call",
  "params": {
    "service": "object",
    "method": "execute_kw",
    "args": [
      "odoo_db",
      2,
      "api_password_123",
      "account.move",
      "create",
      [{
        "move_type": "out_invoice",
        "partner_id": 1,
        "invoice_line_ids": [
          [0, 0, {
            "name": "Services",
            "quantity": 1,
            "price_unit": 100.00
          }]
        ]
      }]
    ]
  },
  "id": 1
}
```

---

## 🔐 Security Best Practices

1. **Use dedicated API user** - Never use admin account
2. **Restrict API permissions** - Only grant necessary access
3. **Enable HTTPS** - Always use SSL in production
4. **Firewall rules** - Restrict access to trusted IPs
5. **Regular backups** - Daily database backups
6. **Strong passwords** - Minimum 16 characters
7. **API rate limiting** - Configure in Odoo settings

---

## 📝 Environment Variables

Create `.env.odoo` file:

```bash
# Odoo Configuration
ODOO_URL=http://localhost:8069
ODOO_DATABASE=odoo_db
ODOO_USERNAME=api@yourcompany.com
ODOO_PASSWORD=api_password_123
ODOO_COMPANY_ID=1

# For production
ODOO_URL=https://odoo.yourcompany.com
ODOO_SSL_VERIFY=true
```

---

## 🧪 Testing Checklist

- [ ] Odoo instance accessible
- [ ] Database created
- [ ] Invoicing app installed
- [ ] API user created
- [ ] API authentication works
- [ ] Can create invoice via API
- [ ] Can search partners via API
- [ ] Can create payment via API

---

## 🛠️ Troubleshooting

### Connection Refused
```bash
# Check if Odoo is running
docker ps | grep odoo
# or
ps aux | grep odoo

# Check port
netstat -tlnp | grep 8069
```

### Authentication Failed
```bash
# Verify credentials
curl -X POST http://localhost:8069/web/session/authenticate \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","method":"call","params":{"db":"odoo_db","login":"api","password":"xxx"},"id":1}'
```

### Module Not Found
```bash
# Install missing module via Apps menu
# Or via command line
./odoo-bin -c odoo.conf -i account -d odoo_db
```

---

## 📚 Resources

- [Odoo 19 Documentation](https://www.odoo.com/documentation/19.0/)
- [Odoo JSON-RPC API Reference](https://www.odoo.com/documentation/19.0/developer/reference/external_api.html)
- [Odoo GitHub Repository](https://github.com/odoo/odoo)
- [Odoo Docker Image](https://hub.docker.com/_/odoo)

---

**Next Step**: Create Odoo MCP Server for AI Employee integration
