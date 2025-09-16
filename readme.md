# FastAPI + MongoDB Employee Management System

A comprehensive Employee Management API built with FastAPI and MongoDB, featuring JWT authentication, CRUD operations, advanced querying, and aggregation pipelines.

## 🏗️ Project Structure

```
employee-management-system/
├── main.py                 # Main FastAPI application
├── config.py              # Configuration settings
├── database.py            # Database connection handler
├── test_api.py            # API testing script
├── sample_data.py         # Sample data insertion script
├── requirements.txt       # Python dependencies
├── .env                   # Environment variables (create this)
└── README.md             # This file
```

## 🚀 Features

### Core CRUD Operations
- ✅ **CREATE**: Add new employees with validation
- ✅ **READ**: Get employee by ID
- ✅ **UPDATE**: Partial updates (only provided fields)
- ✅ **DELETE**: Remove employee records

### Advanced Querying & Aggregation
- ✅ **Filter by Department**: List employees by department
- ✅ **Average Salary**: MongoDB aggregation for salary averages
- ✅ **Skill Search**: Find employees by specific skills
- ✅ **Pagination**: All listing endpoints support pagination
- ✅ **Sorting**: Results sorted by joining date (newest first)

### Bonus Features
- ✅ **JWT Authentication**: Secure protected routes
- ✅ **MongoDB Indexing**: Unique index on employee_id
- ✅ **Schema Validation**: Pydantic models with validation
- ✅ **Error Handling**: Comprehensive error responses
- ✅ **API Documentation**: Auto-generated Swagger docs
- ✅ **Health Check**: System status endpoint

## 🛠️ Prerequisites

1. **Python 3.8+**
2. **MongoDB** (Local installation)
3. **Git** (optional)

## 📥 Installation & Setup

### Step 1: Clone or Create Project

```bash
# Option 1: Clone if you have a repository
git clone <your-repo-url>
cd employee-management-system

# Option 2: Create new directory
mkdir employee-management-system
cd employee-management-system
```

### Step 2: Install MongoDB

#### On Windows:
1. Download MongoDB Community Server from [mongodb.com](https://www.mongodb.com/try/download/community)
2. Install and start MongoDB service
3. Default connection: `mongodb://localhost:27017`

#### On macOS:
```bash
# Using Homebrew
brew tap mongodb/brew
brew install mongodb-community
brew services start mongodb/brew/mongodb-community
```

#### On Linux (Ubuntu/Debian):
```bash
# Import MongoDB public key
wget -qO - https://www.mongodb.org/static/pgp/server-6.0.asc | sudo apt-key add -

# Add MongoDB repository
echo "deb [ arch=amd64,arm64 ] https://repo.mongodb.org/apt/ubuntu focal/mongodb-org/6.0 multiverse" | sudo tee /etc/apt/sources.list.d/mongodb-org-6.0.list

# Install MongoDB
sudo apt update
sudo apt install -y mongodb-org

# Start MongoDB service
sudo systemctl start mongod
sudo systemctl enable mongod
```

### Step 3: Verify MongoDB Installation

```bash
# Check if MongoDB is running
mongosh

# In MongoDB shell:
show dbs
exit
```

### Step 4: Create Python Virtual Environment

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate

# On macOS/Linux:
source venv/bin/activate
```

### Step 5: Install Python Dependencies

Create the files from the artifacts above, then:

```bash
# Install dependencies
pip install -r requirements.txt
```

### Step 6: Create Environment File (Optional)

```bash
# Create .env file
touch .env

# Add these contents to .env:
MONGODB_URL=mongodb://localhost:27017/
DATABASE_NAME=assessment_db
COLLECTION_NAME=employees
SECRET_KEY=your-secret-key-change-in-production-environment
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

### Step 7: Insert Sample Data (Optional)

```bash
python sample_data.py
```

## 🏃‍♂️ Running the Application

### Start the FastAPI Server

```bash
# Method 1: Using the main.py file
python main.py

# Method 2: Using uvicorn directly
uvicorn main:app --host 0.0.0.0 --port 8000 --reload

# Method 3: For development with hot reload
uvicorn main:app --reload
```

The API will be available at:
- **API Base URL**: http://localhost:8000
- **Interactive Docs**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🧪 Testing the API

### Method 1: Automated Testing Script

```bash
# Run the comprehensive test script
python test_api.py
```

### Method 2: Using Swagger UI

1. Go to http://localhost:8000/docs
2. Use the interactive interface to test endpoints
3. For protected endpoints, first authenticate:
   - Click "Authorize" button
   - Use: `username: admin`, `password: admin123`

### Method 3: Using cURL Commands

#### 1. Health Check
```bash
curl -X GET "http://localhost:8000/health"
```

#### 2. Get Authentication Token
```bash
curl -X POST "http://localhost:8000/auth/login" \
     -H "Content-Type: application/json" \
     -d '{"username": "admin", "password": "admin123"}'

# Save the token from response for protected endpoints
# Example response: {"access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...", "token_type": "bearer"}
```

#### 3. Create Employee (Protected)
```bash
curl -X POST "http://localhost:8000/employees" \
     -H "Content-Type: application/json" \
     -H "Authorization: Bearer YOUR_TOKEN_HERE" \
     -d '{
       "employee_id": "E999",
       "name": "Test User",
       "department": "Engineering",
       "salary": 75000,
       "joining_date": "2023-01-15",
       "skills": ["Python", "MongoDB", "APIs"]
     }'
```

#### 4. Get Employee by ID
```bash
curl -X GET "http://localhost:8000/employees/E999"
```

#### 5. Update Employee (Protected)
```bash
curl -X PUT "http://localhost:8000/employees/E999" \
     -H "Content-Type: application/json" \
     -H "Authorization: Bearer YOUR_TOKEN_HERE" \
     -d '{
       "salary": 80000,
       "skills": ["Python", "MongoDB", "APIs", "FastAPI"]
     }'
```

#### 6. List Employees by Department
```bash
curl -X GET "http://localhost:8000/employees?department=Engineering&page=1&limit=10"
```

#### 7. Get Average Salary by Department
```bash
curl -X GET "http://localhost:8000/employees/avg-salary"
```

#### 8. Search Employees by Skill
```bash
curl -X GET "http://localhost:8000/employees/search?skill=Python&page=1&limit=10"
```

#### 9. Delete Employee (Protected)
```bash
curl -X DELETE "http://localhost:8000/employees/E999" \
     -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

### Method 4: Using Postman

1. **Import Collection**: Create a new Postman collection
2. **Set Base URL**: `http://localhost:8000`
3. **Authentication**: 
   - Create a POST request to `/auth/login`
   - Body: `{"username": "admin", "password": "admin123"}`
   - Save the token from response
4. **Protected Endpoints**: Add `Authorization: Bearer TOKEN` header

## 📋 API Endpoints Reference

### Authentication
| Method | Endpoint | Description | Protected |
|--------|----------|-------------|-----------|
| POST | `/auth/login` | Get authentication token | ❌ |

### Core CRUD
| Method | Endpoint | Description | Protected |
|--------|----------|-------------|-----------|
| POST | `/employees` | Create new employee | ✅ |
| GET | `/employees/{employee_id}` | Get employee by ID | ❌ |
| PUT | `/employees/{employee_id}` | Update employee | ✅ |
| DELETE | `/employees/{employee_id}` | Delete employee | ✅ |

### Querying & Aggregation
| Method | Endpoint | Description | Protected |
|--------|----------|-------------|-----------|
| GET | `/employees` | List employees (with filters) | ❌ |
| GET | `/employees/avg-salary` | Average salary by department | ❌ |
| GET | `/employees/search` | Search by skill | ❌ |

### System
| Method | Endpoint | Description | Protected |
|--------|----------|-------------|-----------|
| GET | `/` | Root endpoint info | ❌ |
| GET | `/health` | Health check | ❌ |
| GET | `/docs` | Swagger documentation | ❌ |

## 📊 Sample Data Structure

### Employee Document
```json
{
  "employee_id": "E123",
  "name": "John Doe",
  "department": "Engineering",
  "salary": 75000,
  "joining_date": "2023-01-15",
  "skills": ["Python", "MongoDB", "APIs"]
}
```

### Authentication Request
```json
{
  "username": "admin",
  "password": "admin123"
}
```

### Update Request (Partial)
```json
{
  "salary": 80000,
  "skills": ["Python", "MongoDB", "APIs", "FastAPI"]
}
```

## 🔍 Query Parameters

### Pagination (Available on listing endpoints)
- `page`: Page number (default: 1, min: 1)
- `limit`: Items per page (default: 10, min: 1, max: 100)

### Filtering
- `department`: Filter employees by department
- `skill`: Search employees by skill

## ⚠️ Error Responses

The API returns standard HTTP status codes with detailed error messages:

```json
{
  "detail": "Employee ID already exists"
}
```

Common status codes:
- `200`: Success
- `201`: Created
- `400`: Bad Request (validation errors)
- `401`: Unauthorized (invalid/missing token)
- `404`: Not Found
- `500`: Internal Server Error

## 🛡️ Security Features

1. **JWT Authentication**: Secure token-based authentication
2. **Password Hashing**: Using bcrypt for secure password storage
3. **Input Validation**: Pydantic models validate all inputs
4. **Unique Constraints**: MongoDB unique index on employee_id
5. **CORS Support**: Configurable cross-origin requests

## 📈 Performance Features

1. **Database Indexing**: Optimized queries with MongoDB indexes
2. **Pagination**: Efficient data loading for large datasets
3. **Aggregation Pipeline**: Optimized MongoDB aggregations
4. **Connection Pooling**: Efficient database connections

## 🔧 Configuration

### Environment Variables
```bash
MONGODB_URL=mongodb://localhost:27017/
DATABASE_NAME=assessment_db
COLLECTION_NAME=employees
SECRET_KEY=your-secret-key-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

### Default Authentication
- **Username**: `admin`
- **Password**: `admin123`
- **Token Expiry**: 30 minutes

## 🐛 Troubleshooting

### Common Issues

#### 1. MongoDB Connection Error
```
Failed to connect to MongoDB: [Errno 111] Connection refused
```
**Solution**: 
- Ensure MongoDB is running: `sudo systemctl start mongod`
- Check MongoDB status: `sudo systemctl status mongod`
- Verify connection string in config

#### 2. Port Already in Use
```
OSError: [Errno 98] Address already in use
```
**Solution**:
- Kill process using port 8000: `sudo kill -9 $(lsof -t -i:8000)`
- Or use different port: `uvicorn main:app --port 8001`

#### 3. Module Not Found Error
```
ModuleNotFoundError: No module named 'fastapi'
```
**Solution**:
- Activate virtual environment: `source venv/bin/activate`
- Install dependencies: `pip install -r requirements.txt`

#### 4. Authentication Failed
```
{"detail": "Invalid authentication"}
```
**Solution**:
- Check token expiry (30 minutes default)
- Use correct credentials: `admin` / `admin123`
- Include `Bearer ` prefix in Authorization header

### MongoDB Shell Commands

```bash
# Connect to MongoDB
mongosh

# Switch to assessment database
use assessment_db

# View all employees
db.employees.find().pretty()

# Count employees by department
db.employees.aggregate([
  {$group: {_id: "$department", count: {$sum: 1}}}
])

# Drop collection (reset data)
db.employees.drop()
```

## 🚀 Production Deployment

### Environment Setup
1. **Change Secret Key**: Use a strong, random secret key
2. **Database Security**: Enable MongoDB authentication
3. **HTTPS**: Use SSL/TLS certificates
4. **Environment Variables**: Use proper environment variable management
5. **Logging**: Configure appropriate logging levels
6. **Monitoring**: Add health checks and monitoring


## 📚 Additional Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [MongoDB Documentation](https://docs.mongodb.com/)
- [PyMongo Documentation](https://pymongo.readthedocs.io/)
- [Pydantic Documentation](https://pydantic-docs.helpmanual.io/)

