# database.py
from pymongo import MongoClient, ASCENDING, DESCENDING
from pymongo.errors import ConnectionFailure, DuplicateKeyError
from config import settings
import logging
from typing import Optional, Dict, Any, List

# Configure logging
logger = logging.getLogger(__name__)

class Database:
    """Database connection and operations handler"""
    
    _instance = None
    _client = None
    _database = None
    
    def __new__(cls):
        """Singleton pattern to ensure only one database connection"""
        if cls._instance is None:
            cls._instance = super(Database, cls).__new__(cls)
        return cls._instance
    
    def __init__(self):
        """Initialize database connection"""
        if self._client is None:
            self.connect()
    
    def connect(self):
        """Establish MongoDB connection"""
        try:
            self._client = MongoClient(
                settings.mongodb_url,
                serverSelectionTimeoutMS=5000,  # 5 second timeout
                connectTimeoutMS=5000,
                socketTimeoutMS=5000
            )
            
            # Test the connection
            self._client.admin.command('ismaster')
            
            # Get database
            self._database = self._client[settings.database_name]
            
            # Initialize collections and indexes
            self._initialize_collections()
            
            logger.info(f"Connected to MongoDB at {settings.mongodb_url}")
            logger.info(f"Using database: {settings.database_name}")
            
        except ConnectionFailure as e:
            logger.error(f"Failed to connect to MongoDB: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error connecting to MongoDB: {e}")
            raise
    
    def _initialize_collections(self):
        """Initialize collections and create indexes"""
        try:
            # Get employees collection
            employees_collection = self._database[settings.collection_name]
            
            # Create unique index on employee_id
            employees_collection.create_index("employee_id", unique=True)
            logger.info("Created unique index on employee_id")
            
            # Create index on department for faster filtering
            employees_collection.create_index("department")
            logger.info("Created index on department")
            
            # Create index on joining_date for sorting
            employees_collection.create_index("joining_date")
            logger.info("Created index on joining_date")
            
            # Create index on skills array for faster searching
            employees_collection.create_index("skills")
            logger.info("Created index on skills")
            
        except Exception as e:
            logger.warning(f"Error creating indexes: {e}")
    
    def get_collection(self, collection_name: str = None):
        """Get MongoDB collection"""
        if self._database is None:
            self.connect()
        
        collection_name = collection_name or settings.collection_name
        return self._database[collection_name]
    
    def get_client(self):
        """Get MongoDB client"""
        if self._client is None:
            self.connect()
        return self._client
    
    def get_database(self):
        """Get MongoDB database"""
        if self._database is None:
            self.connect()
        return self._database
    
    def test_connection(self) -> bool:
        """Test database connection"""
        try:
            if self._client is None:
                self.connect()
            
            # Ping the database
            self._client.admin.command('ismaster')
            return True
            
        except Exception as e:
            logger.error(f"Database connection test failed: {e}")
            return False
    
    def close_connection(self):
        """Close database connection"""
        if self._client:
            self._client.close()
            self._client = None
            self._database = None
            logger.info("Database connection closed")
    
    def drop_collection(self, collection_name: str = None):
        """Drop collection (use with caution!)"""
        try:
            collection_name = collection_name or settings.collection_name
            collection = self.get_collection(collection_name)
            collection.drop()
            logger.warning(f"Dropped collection: {collection_name}")
        except Exception as e:
            logger.error(f"Error dropping collection {collection_name}: {e}")
            raise
    
    def get_collection_stats(self, collection_name: str = None) -> Dict[str, Any]:
        """Get collection statistics"""
        try:
            collection_name = collection_name or settings.collection_name
            collection = self.get_collection(collection_name)
            
            stats = {
                "document_count": collection.count_documents({}),
                "collection_name": collection_name,
                "database_name": settings.database_name
            }
            
            return stats
            
        except Exception as e:
            logger.error(f"Error getting collection stats: {e}")
            return {}

class EmployeeRepository:
    """Repository pattern for employee operations"""
    
    def __init__(self):
        self.db = Database()
        self.collection = self.db.get_collection()
    
    def create_employee(self, employee_data: Dict[str, Any]) -> str:
        """Create a new employee"""
        try:
            result = self.collection.insert_one(employee_data)
            logger.info(f"Employee created with ID: {result.inserted_id}")
            return str(result.inserted_id)
        except DuplicateKeyError:
            logger.warning(f"Duplicate employee_id: {employee_data.get('employee_id')}")
            raise
        except Exception as e:
            logger.error(f"Error creating employee: {e}")
            raise
    
    def get_employee_by_id(self, employee_id: str) -> Optional[Dict[str, Any]]:
        """Get employee by employee_id"""
        try:
            employee = self.collection.find_one({"employee_id": employee_id})
            if employee:
                employee['_id'] = str(employee['_id'])
            return employee
        except Exception as e:
            logger.error(f"Error fetching employee {employee_id}: {e}")
            raise
    
    def update_employee(self, employee_id: str, update_data: Dict[str, Any]) -> bool:
        """Update employee data"""
        try:
            result = self.collection.update_one(
                {"employee_id": employee_id},
                {"$set": update_data}
            )
            logger.info(f"Employee {employee_id} updated. Modified count: {result.modified_count}")
            return result.modified_count > 0
        except Exception as e:
            logger.error(f"Error updating employee {employee_id}: {e}")
            raise
    
    def delete_employee(self, employee_id: str) -> bool:
        """Delete employee"""
        try:
            result = self.collection.delete_one({"employee_id": employee_id})
            logger.info(f"Employee {employee_id} deleted. Deleted count: {result.deleted_count}")
            return result.deleted_count > 0
        except Exception as e:
            logger.error(f"Error deleting employee {employee_id}: {e}")
            raise
    
    def list_employees(self, filters: Dict[str, Any] = None, 
                      page: int = 1, limit: int = 10,
                      sort_field: str = "joining_date", 
                      sort_order: int = DESCENDING) -> List[Dict[str, Any]]:
        """List employees with pagination and filtering"""
        try:
            skip = (page - 1) * limit
            filters = filters or {}
            
            cursor = self.collection.find(filters).sort(sort_field, sort_order).skip(skip).limit(limit)
            
            employees = []
            for employee in cursor:
                employee['_id'] = str(employee['_id'])
                employees.append(employee)
            
            logger.info(f"Retrieved {len(employees)} employees")
            return employees
            
        except Exception as e:
            logger.error(f"Error listing employees: {e}")
            raise
    
    def get_average_salary_by_department(self) -> List[Dict[str, Any]]:
        """Get average salary by department using aggregation"""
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
            
            result = list(self.collection.aggregate(pipeline))
            logger.info(f"Calculated average salary for {len(result)} departments")
            return result
            
        except Exception as e:
            logger.error(f"Error calculating average salary: {e}")
            raise
    
    def search_by_skill(self, skill: str, page: int = 1, limit: int = 10) -> List[Dict[str, Any]]:
        """Search employees by skill"""
        try:
            skip = (page - 1) * limit
            query_filter = {"skills": {"$in": [skill]}}
            
            cursor = self.collection.find(query_filter).skip(skip).limit(limit)
            
            employees = []
            for employee in cursor:
                employee['_id'] = str(employee['_id'])
                employees.append(employee)
            
            logger.info(f"Found {len(employees)} employees with skill: {skill}")
            return employees
            
        except Exception as e:
            logger.error(f"Error searching employees by skill {skill}: {e}")
            raise
    
    def get_employee_count(self, filters: Dict[str, Any] = None) -> int:
        """Get total count of employees"""
        try:
            filters = filters or {}
            count = self.collection.count_documents(filters)
            return count
        except Exception as e:
            logger.error(f"Error counting employees: {e}")
            raise

# Global database instance
database = Database()

# Global repository instance
employee_repo = EmployeeRepository()