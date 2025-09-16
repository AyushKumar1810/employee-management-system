# test_api.py
import requests
import json
import sys
import time
from typing import Optional, Dict, Any

# API base URL
BASE_URL = "http://localhost:8000"

class APITester:
    """Comprehensive API testing class"""
    
    def __init__(self, base_url: str = BASE_URL):
        self.base_url = base_url
        self.token: Optional[str] = None
        self.headers = {"Content-Type": "application/json"}
        self.test_results = []
    
    def log_test(self, test_name: str, success: bool, message: str = ""):
        """Log test results"""
        status = "✅ PASS" if success else "❌ FAIL"
        result = {
            "test": test_name,
            "status": success,
            "message": message
        }
        self.test_results.append(result)
        print(f"{status}: {test_name}")
        if message:
            print(f"    {message}")
        print()
    
    def check_server_running(self) -> bool:
        """Check if the API server is running"""
        print("🔍 Checking if API server is running...")
        try:
            response = requests.get(f"{self.base_url}/health", timeout=5)
            if response.status_code == 200:
                self.log_test("Server Health Check", True, "API server is running")
                return True
            else:
                self.log_test("Server Health Check", False, f"Health check failed: {response.status_code}")
                return False
        except requests.exceptions.ConnectionError:
            self.log_test("Server Health Check", False, 
                         "Cannot connect to API server. Make sure it's running on localhost:8000")
            return False
        except Exception as e:
            self.log_test("Server Health Check", False, f"Unexpected error: {str(e)}")
            return False
    
    def login(self) -> bool:
        """Authenticate and get token"""
        print("🔐 Testing Authentication...")
        
        login_data = {
            "username": "admin",
            "password": "admin123"
        }
        
        try:
            response = requests.post(f"{self.base_url}/auth/login", json=login_data)
            
            if response.status_code == 200:
                token_data = response.json()
                self.token = token_data["access_token"]
                self.headers["Authorization"] = f"Bearer {self.token}"
                self.log_test("Authentication", True, "Login successful, token received")
                return True
            else:
                self.log_test("Authentication", False, f"Login failed: {response.status_code}")
                return False
                
        except Exception as e:
            self.log_test("Authentication", False, f"Login error: {str(e)}")
            return False
    
    def test_create_employee(self, employee_data: Dict[str, Any] = None) -> bool:
        """Test creating a new employee"""
        print("👤 Testing Create Employee...")
        
        if employee_data is None:
            employee_data = {
                "employee_id": "E123",
                "name": "John Doe",
                "department": "Engineering",
                "salary": 75000,
                "joining_date": "2023-01-15",
                "skills": ["Python", "MongoDB", "APIs"]
            }
        
        try:
            response = requests.post(f"{self.base_url}/employees", 
                                   json=employee_data, 
                                   headers=self.headers)
            
            if response.status_code == 201:
                result = response.json()
                self.log_test("Create Employee", True, 
                             f"Employee {result['employee_id']} created successfully")
                return True
            elif response.status_code == 400 and "already exists" in response.text:
                self.log_test("Create Employee", True, 
                             "Employee already exists (expected for duplicate test)")
                return True
            else:
                self.log_test("Create Employee", False, 
                             f"Failed: {response.status_code} - {response.text}")
                return False
                
        except Exception as e:
            self.log_test("Create Employee", False, f"Error: {str(e)}")
            return False
    
    def test_get_employee(self, employee_id: str = "E123") -> bool:
        """Test getting employee by ID"""
        print(f"🔍 Testing Get Employee {employee_id}...")
        
        try:
            response = requests.get(f"{self.base_url}/employees/{employee_id}")
            
            if response.status_code == 200:
                employee = response.json()
                self.log_test("Get Employee", True, 
                             f"Retrieved employee: {employee['name']}")
                return True
            elif response.status_code == 404:
                self.log_test("Get Employee", False, "Employee not found")
                return False
            else:
                self.log_test("Get Employee", False, 
                             f"Failed: {response.status_code} - {response.text}")
                return False
                
        except Exception as e:
            self.log_test("Get Employee", False, f"Error: {str(e)}")
            return False
    
    def test_update_employee(self, employee_id: str = "E123") -> bool:
        """Test updating employee"""
        print(f"✏️ Testing Update Employee {employee_id}...")
        
        update_data = {
            "salary": 80000,
            "skills": ["Python", "MongoDB", "APIs", "FastAPI"]
        }
        
        try:
            response = requests.put(f"{self.base_url}/employees/{employee_id}",
                                  json=update_data,
                                  headers=self.headers)
            
            if response.status_code == 200:
                employee = response.json()
                self.log_test("Update Employee", True, 
                             f"Employee updated. New salary: ${employee['salary']}")
                return True
            elif response.status_code == 404:
                self.log_test("Update Employee", False, "Employee not found")
                return False
            else:
                self.log_test("Update Employee", False, 
                             f"Failed: {response.status_code} - {response.text}")
                return False
                
        except Exception as e:
            self.log_test("Update Employee", False, f"Error: {str(e)}")
            return False
    
    def test_list_employees_by_department(self, department: str = "Engineering") -> bool:
        """Test listing employees by department"""
        print(f"📋 Testing List Employees by Department: {department}...")
        
        try:
            response = requests.get(f"{self.base_url}/employees?department={department}")
            
            if response.status_code == 200:
                employees = response.json()
                self.log_test("List Employees by Department", True, 
                             f"Found {len(employees)} employees in {department}")
                return True
            else:
                self.log_test("List Employees by Department", False, 
                             f"Failed: {response.status_code} - {response.text}")
                return False
                
        except Exception as e:
            self.log_test("List Employees by Department", False, f"Error: {str(e)}")
            return False
    
    def test_average_salary(self) -> bool:
        """Test average salary aggregation"""
        print("💰 Testing Average Salary by Department...")
        
        try:
            response = requests.get(f"{self.base_url}/employees/avg-salary")
            
            if response.status_code == 200:
                avg_salaries = response.json()
                self.log_test("Average Salary Calculation", True, 
                             f"Calculated averages for {len(avg_salaries)} departments")
                
                # Print the results
                for dept in avg_salaries:
                    print(f"    {dept['department']}: ${dept['avg_salary']}")
                return True
            else:
                self.log_test("Average Salary Calculation", False, 
                             f"Failed: {response.status_code} - {response.text}")
                return False
                
        except Exception as e:
            self.log_test("Average Salary Calculation", False, f"Error: {str(e)}")
            return False
    
    def test_search_by_skill(self, skill: str = "Python") -> bool:
        """Test searching employees by skill"""
        print(f"🔍 Testing Search Employees by Skill: {skill}...")
        
        try:
            response = requests.get(f"{self.base_url}/employees/search?skill={skill}")
            
            if response.status_code == 200:
                employees = response.json()
                self.log_test("Search by Skill", True, 
                             f"Found {len(employees)} employees with {skill} skill")
                return True
            else:
                self.log_test("Search by Skill", False, 
                             f"Failed: {response.status_code} - {response.text}")
                return False
                
        except Exception as e:
            self.log_test("Search by Skill", False, f"Error: {str(e)}")
            return False
    
    def test_pagination(self) -> bool:
        """Test pagination functionality"""
        print("📄 Testing Pagination...")
        
        try:
            # Test with pagination parameters
            response = requests.get(f"{self.base_url}/employees?page=1&limit=2")
            
            if response.status_code == 200:
                employees = response.json()
                self.log_test("Pagination", True, 
                             f"Retrieved {len(employees)} employees (limit=2)")
                return True
            else:
                self.log_test("Pagination", False, 
                             f"Failed: {response.status_code} - {response.text}")
                return False
                
        except Exception as e:
            self.log_test("Pagination", False, f"Error: {str(e)}")
            return False
    
    def test_delete_employee(self, employee_id: str = "E999") -> bool:
        """Test deleting employee"""
        print(f"🗑️ Testing Delete Employee {employee_id}...")
        
        try:
            response = requests.delete(f"{self.base_url}/employees/{employee_id}",
                                     headers=self.headers)
            
            if response.status_code == 200:
                result = response.json()
                self.log_test("Delete Employee", True, result.get("message", "Deleted"))
                return True
            elif response.status_code == 404:
                self.log_test("Delete Employee", True, "Employee not found (expected)")
                return True
            else:
                self.log_test("Delete Employee", False, 
                             f"Failed: {response.status_code} - {response.text}")
                return False
                
        except Exception as e:
            self.log_test("Delete Employee", False, f"Error: {str(e)}")
            return False
    
    def test_validation_errors(self) -> bool:
        """Test validation error handling"""
        print("🚫 Testing Validation Errors...")
        
        # Test invalid employee data
        invalid_employee = {
            "employee_id": "",  # Empty ID
            "name": "",  # Empty name
            "department": "Engineering",
            "salary": -1000,  # Negative salary
            "joining_date": "invalid-date",  # Invalid date
            "skills": []  # Empty skills
        }
        
        try:
            response = requests.post(f"{self.base_url}/employees", 
                                   json=invalid_employee, 
                                   headers=self.headers)
            
            if response.status_code == 422:  # Validation error
                self.log_test("Validation Error Handling", True, 
                             "Validation errors properly caught")
                return True
            else:
                self.log_test("Validation Error Handling", False, 
                             f"Expected validation error, got: {response.status_code}")
                return False
                
        except Exception as e:
            self.log_test("Validation Error Handling", False, f"Error: {str(e)}")
            return False
    
    def test_unauthorized_access(self) -> bool:
        """Test unauthorized access to protected endpoints"""
        print("🔒 Testing Unauthorized Access...")
        
        # Temporarily remove authorization header
        headers_without_auth = {"Content-Type": "application/json"}
        
        employee_data = {
            "employee_id": "E999",
            "name": "Test User",
            "department": "Engineering",
            "salary": 70000,
            "joining_date": "2023-01-01",
            "skills": ["Testing"]
        }
        
        try:
            response = requests.post(f"{self.base_url}/employees", 
                                   json=employee_data, 
                                   headers=headers_without_auth)
            
            if response.status_code == 403 or response.status_code == 401:
                self.log_test("Unauthorized Access Protection", True, 
                             "Protected endpoint properly secured")
                return True
            else:
                self.log_test("Unauthorized Access Protection", False, 
                             f"Expected 401/403, got: {response.status_code}")
                return False
                
        except Exception as e:
            self.log_test("Unauthorized Access Protection", False, f"Error: {str(e)}")
            return False
    
    def create_sample_data(self) -> bool:
        """Create multiple employees for testing"""
        print("📊 Creating Sample Data...")
        
        employees = [
            {
                "employee_id": "E124",
                "name": "Jane Smith",
                "department": "HR",
                "salary": 65000,
                "joining_date": "2023-02-20",
                "skills": ["Communication", "Leadership", "Excel"]
            },
            {
                "employee_id": "E125",
                "name": "Bob Johnson",
                "department": "Engineering",
                "salary": 85000,
                "joining_date": "2023-03-10",
                "skills": ["Java", "Spring", "MySQL"]
            },
            {
                "employee_id": "E126",
                "name": "Alice Brown",
                "department": "HR",
                "salary": 55000,
                "joining_date": "2023-04-05",
                "skills": ["Recruitment", "Training", "Excel"]
            },
            {
                "employee_id": "E127",
                "name": "Charlie Wilson",
                "department": "Engineering",
                "salary": 90000,
                "joining_date": "2023-01-08",
                "skills": ["Python", "React", "Node.js", "AWS"]
            }
        ]
        
        success_count = 0
        for emp in employees:
            if self.test_create_employee(emp):
                success_count += 1
            time.sleep(0.1)  # Small delay between requests
        
        success = success_count > 0
        self.log_test("Sample Data Creation", success, 
                     f"Created {success_count}/{len(employees)} employees")
        return success
    
    def test_api_documentation(self) -> bool:
        """Test API documentation endpoint"""
        print("📚 Testing API Documentation...")
        
        try:
            response = requests.get(f"{self.base_url}/docs")
            
            if response.status_code == 200:
                self.log_test("API Documentation", True, 
                             "Swagger documentation accessible")
                return True
            else:
                self.log_test("API Documentation", False, 
                             f"Documentation not accessible: {response.status_code}")
                return False
                
        except Exception as e:
            self.log_test("API Documentation", False, f"Error: {str(e)}")
            return False
    
    def print_summary(self):
        """Print test summary"""
        print("\n" + "="*50)
        print("🎯 TEST SUMMARY")
        print("="*50)
        
        total_tests = len(self.test_results)
        passed_tests = sum(1 for result in self.test_results if result["status"])
        failed_tests = total_tests - passed_tests
        
        print(f"Total Tests: {total_tests}")
        print(f"✅ Passed: {passed_tests}")
        print(f"❌ Failed: {failed_tests}")
        print(f"Success Rate: {(passed_tests/total_tests*100):.1f}%")
        
        if failed_tests > 0:
            print(f"\n🔍 Failed Tests:")
            for result in self.test_results:
                if not result["status"]:
                    print(f"  - {result['test']}: {result['message']}")
        
        print("\n" + "="*50)
    
    def run_all_tests(self):
        """Run comprehensive test suite"""
        print("🚀 Starting Comprehensive API Test Suite...")
        print("="*50)
        
        # Check if server is running
        if not self.check_server_running():
            print("❌ Cannot proceed with tests. Please start the API server first.")
            print("Run: python main.py")
            return
        
        # Test authentication
        if not self.login():
            print("❌ Cannot proceed with tests that require authentication.")
            return
        
        # Run all tests
        test_methods = [
            self.test_api_documentation,
            self.test_create_employee,
            self.create_sample_data,
            self.test_get_employee,
            self.test_update_employee,
            self.test_list_employees_by_department,
            self.test_average_salary,
            self.test_search_by_skill,
            self.test_pagination,
            self.test_validation_errors,
            self.test_unauthorized_access,
            # self.test_delete_employee,  # Uncomment to test deletion
        ]
        
        for test_method in test_methods:
            try:
                test_method()
            except Exception as e:
                print(f"❌ Unexpected error in {test_method.__name__}: {str(e)}")
            
            time.sleep(0.5)  # Small delay between tests
        
        # Print final summary
        self.print_summary()

def main():
    """Main function to run tests"""
    if len(sys.argv) > 1:
        # Allow custom base URL
        base_url = sys.argv[1]
    else:
        base_url = BASE_URL
    
    tester = APITester(base_url)
    tester.run_all_tests()

if __name__ == "__main__":
    main()