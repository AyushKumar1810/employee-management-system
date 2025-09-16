# main.py
from fastapi import FastAPI, HTTPException, Depends, status, Query
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pymongo import MongoClient, ASCENDING, DESCENDING
from pymongo.errors import DuplicateKeyError
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta
import os
import jwt
from passlib.context import CryptContext
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Employee Management System",
    description="A comprehensive employee management API with MongoDB",
    version="1.0.0"
)

# Security setup
SECRET_KEY = "your-secret-key-change-in-production"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

security = HTTPBearer()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# MongoDB connection
try:
    client = MongoClient("mongodb://localhost:27017/")
    db = client.assessment_db
    employees_collection = db.employees
    
    # Create unique index on employee_id
    employees_collection.create_index("employee_id", unique=True)
    logger.info("Connected to MongoDB and created unique index on employee_id")
except Exception as e:
    logger.error(f"Failed to connect to MongoDB: {e}")
    raise

# Pydantic models
class EmployeeBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    department: str = Field(..., min_length=1, max_length=50)
    salary: float = Field(..., gt=0)
    joining_date: str = Field(..., pattern=r'^\d{4}-\d{2}-\d{2}$')
    skills: List[str] = Field(..., min_items=1)

class EmployeeCreate(EmployeeBase):
    employee_id: str = Field(..., min_length=1, max_length=20)

class EmployeeUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    department: Optional[str] = Field(None, min_length=1, max_length=50)
    salary: Optional[float] = Field(None, gt=0)
    joining_date: Optional[str] = Field(None, pattern=r'^\d{4}-\d{2}-\d{2}$')
    skills: Optional[List[str]] = Field(None, min_items=1)

class EmployeeResponse(EmployeeBase):
    employee_id: str

class Token(BaseModel):
    access_token: str
    token_type: str

class UserLogin(BaseModel):
    username: str
    password: str

class DepartmentAvgSalary(BaseModel):
    department: str
    avg_salary: float

# Authentication functions
def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        payload = jwt.decode(credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise HTTPException(status_code=401, detail="Invalid authentication")
        return username
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Invalid authentication")

# Utility functions
def employee_serializer(employee) -> dict:
    """Convert MongoDB document to dictionary"""
    if employee:
        employee['_id'] = str(employee['_id'])
        return employee
    return None

def validate_date_format(date_string: str) -> bool:
    """Validate date format YYYY-MM-DD"""
    try:
        datetime.strptime(date_string, '%Y-%m-%d')
        return True
    except ValueError:
        return False

# Authentication endpoints
@app.post("/auth/login", response_model=Token)
async def login(user_data: UserLogin):
    # Simple authentication (in production, use proper user management)
    if user_data.username == "admin" and user_data.password == "admin123":
        access_token = create_access_token(data={"sub": user_data.username})
        return {"access_token": access_token, "token_type": "bearer"}
    raise HTTPException(status_code=401, detail="Invalid credentials")

# Core CRUD endpoints
@app.post("/employees", response_model=EmployeeResponse, status_code=status.HTTP_201_CREATED)
async def create_employee(employee: EmployeeCreate, username: str = Depends(verify_token)):
    """Create a new employee record"""
    try:
        # Validate date format
        if not validate_date_format(employee.joining_date):
            raise HTTPException(status_code=400, detail="Invalid date format. Use YYYY-MM-DD")
        
        employee_dict = employee.dict()
        result = employees_collection.insert_one(employee_dict)
        
        if result.inserted_id:
            logger.info(f"Employee {employee.employee_id} created successfully")
            return EmployeeResponse(**employee_dict)
        
    except DuplicateKeyError:
        raise HTTPException(status_code=400, detail="Employee ID already exists")
    except Exception as e:
        logger.error(f"Error creating employee: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@app.get("/employees/{employee_id}", response_model=EmployeeResponse)
async def get_employee(employee_id: str):
    """Get employee by ID"""
    try:
        employee = employees_collection.find_one({"employee_id": employee_id})
        if employee:
            return EmployeeResponse(**employee_serializer(employee))
        raise HTTPException(status_code=404, detail="Employee not found")
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching employee: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@app.put("/employees/{employee_id}", response_model=EmployeeResponse)
async def update_employee(employee_id: str, employee_update: EmployeeUpdate, username: str = Depends(verify_token)):
    """Update employee details (partial updates allowed)"""
    try:
        # Check if employee exists
        existing_employee = employees_collection.find_one({"employee_id": employee_id})
        if not existing_employee:
            raise HTTPException(status_code=404, detail="Employee not found")
        
        # Build update dictionary with only provided fields
        update_data = {}
        for field, value in employee_update.dict(exclude_unset=True).items():
            if value is not None:
                if field == "joining_date" and not validate_date_format(value):
                    raise HTTPException(status_code=400, detail="Invalid date format. Use YYYY-MM-DD")
                update_data[field] = value
        
        if not update_data:
            raise HTTPException(status_code=400, detail="No fields to update")
        
        # Update the employee
        result = employees_collection.update_one(
            {"employee_id": employee_id},
            {"$set": update_data}
        )
        
        if result.modified_count > 0:
            updated_employee = employees_collection.find_one({"employee_id": employee_id})
            logger.info(f"Employee {employee_id} updated successfully")
            return EmployeeResponse(**employee_serializer(updated_employee))
        
        # If no changes were made, return current employee
        return EmployeeResponse(**employee_serializer(existing_employee))
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating employee: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@app.delete("/employees/{employee_id}")
async def delete_employee(employee_id: str, username: str = Depends(verify_token)):
    """Delete employee by ID"""
    try:
        result = employees_collection.delete_one({"employee_id": employee_id})
        
        if result.deleted_count > 0:
            logger.info(f"Employee {employee_id} deleted successfully")
            return {"message": f"Employee {employee_id} deleted successfully"}
        
        raise HTTPException(status_code=404, detail="Employee not found")
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting employee: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

# Querying & Aggregation endpoints
@app.get("/employees", response_model=List[EmployeeResponse])
async def list_employees_by_department(
    department: Optional[str] = Query(None, description="Filter by department"),
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(10, ge=1, le=100, description="Items per page")
):
    """List employees by department with pagination, sorted by joining_date (newest first)"""
    try:
        skip = (page - 1) * limit
        
        # Build query filter
        query_filter = {}
        if department:
            query_filter["department"] = department
        
        # Execute query with sorting and pagination
        cursor = employees_collection.find(query_filter).sort("joining_date", DESCENDING).skip(skip).limit(limit)
        employees = []
        
        for employee in cursor:
            employees.append(EmployeeResponse(**employee_serializer(employee)))
        
        return employees
        
    except Exception as e:
        logger.error(f"Error listing employees: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@app.get("/employees/avg-salary", response_model=List[DepartmentAvgSalary])
async def get_average_salary_by_department():
    """Get average salary by department using MongoDB aggregation"""
    try:
        pipeline = [
            {
                "$group": {
                    "_id": "$department",
                    "avg_salary": {"$avg": "$salary"}
                }
            },
            {
                "$project": {
                    "_id": 0,
                    "department": "$_id",
                    "avg_salary": {"$round": ["$avg_salary", 2]}
                }
            },
            {
                "$sort": {"department": 1}
            }
        ]
        
        result = list(employees_collection.aggregate(pipeline))
        return [DepartmentAvgSalary(**item) for item in result]
        
    except Exception as e:
        logger.error(f"Error calculating average salary: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@app.get("/employees/search", response_model=List[EmployeeResponse])
async def search_employees_by_skill(
    skill: str = Query(..., description="Skill to search for"),
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(10, ge=1, le=100, description="Items per page")
):
    """Search employees by skill with pagination"""
    try:
        skip = (page - 1) * limit
        
        # Use MongoDB's $in operator to search in skills array
        query_filter = {"skills": {"$in": [skill]}}
        
        cursor = employees_collection.find(query_filter).skip(skip).limit(limit)
        employees = []
        
        for employee in cursor:
            employees.append(EmployeeResponse(**employee_serializer(employee)))
        
        return employees
        
    except Exception as e:
        logger.error(f"Error searching employees by skill: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    try:
        # Test MongoDB connection
        client.admin.command('ismaster')
        return {"status": "healthy", "database": "connected"}
    except Exception as e:
        return {"status": "unhealthy", "database": "disconnected", "error": str(e)}

# Root endpoint
@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "Employee Management System API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)