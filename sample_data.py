# sample_data.py
from pymongo import MongoClient
from pymongo.errors import DuplicateKeyError, ConnectionFailure
import json
import sys
from datetime import datetime, timedelta
import random

# MongoDB connection settings
MONGODB_URL = "mongodb://localhost:27017/"
DATABASE_NAME = "assessment_db"
COLLECTION_NAME = "employees"

class SampleDataInserter:
    """Class to handle sample data insertion into MongoDB"""
    
    def __init__(self, mongodb_url: str = MONGODB_URL, 
                 db_name: str = DATABASE_NAME, 
                 collection_name: str = COLLECTION_NAME):
        self.mongodb_url = mongodb_url
        self.db_name = db_name
        self.collection_name = collection_name
        self.client = None
        self.db = None
        self.collection = None
    
    def connect(self):
        """Connect to MongoDB"""
        try:
            self.client = MongoClient(self.mongodb_url, serverSelectionTimeoutMS=5000)
            # Test the connection
            self.client.admin.command('ismaster')
            self.db = self.client[self.db_name]
            self.collection = self.db[self.collection_name]
            print(f"✅ Connected to MongoDB: {self.db_name}.{self.collection_name}")
            return True
        except ConnectionFailure:
            print(f"❌ Failed to connect to MongoDB at {self.mongodb_url}")
            print("Make sure MongoDB is running!")
            return False
        except Exception as e:
            print(f"❌ Error connecting to MongoDB: {e}")
            return False
    
    def create_indexes(self):
        """Create necessary indexes"""
        try:
            # Create unique index on employee_id
            self.collection.create_index("employee_id", unique=True)
            print("✅ Created unique index on employee_id")
            
            # Create other useful indexes
            self.collection.create_index("department")
            self.collection.create_index("joining_date")
            self.collection.create_index("skills")
            print("✅ Created additional indexes for performance")
            
        except Exception as e:
            print(f"⚠️ Warning: Could not create indexes: {e}")
    
    def clear_existing_data(self):
        """Clear existing data (optional)"""
        try:
            result = self.collection.delete_many({})
            print(f"🗑️ Cleared {result.deleted_count} existing documents")
        except Exception as e:
            print(f"⚠️ Warning: Could not clear existing data: {e}")
    
    def get_sample_employees(self):
        """Generate sample employee data"""
        
        # Define sample data
        departments = ["Engineering", "HR", "Marketing", "Sales", "Finance", "Operations"]
        
        skills_by_dept = {
            "Engineering": [
                ["Python", "Django", "MongoDB"],
                ["Java", "Spring", "MySQL"],
                ["JavaScript", "React", "Node.js"],
                ["Python", "FastAPI", "PostgreSQL"],
                ["C++", "Linux", "Docker"],
                ["Python", "Machine Learning", "TensorFlow"],
                ["Go", "Kubernetes", "AWS"],
                ["PHP", "Laravel", "Redis"]
            ],
            "HR": [
                ["Recruitment", "Training", "Excel"],
                ["Communication", "Leadership", "HRIS"],
                ["Employee Relations", "Payroll", "Benefits"],
                ["Performance Management", "Coaching", "Analytics"]
            ],
            "Marketing": [
                ["Digital Marketing", "SEO", "Analytics"],
                ["Content Marketing", "Social Media", "Copywriting"],
                ["Email Marketing", "CRM", "Adobe Creative"],
                ["Brand Management", "Market Research", "Campaigns"]
            ],
            "Sales": [
                ["CRM", "Lead Generation", "Negotiation"],
                ["Account Management", "Presentations", "Salesforce"],
                ["B2B Sales", "Cold Calling", "Pipeline Management"],
                ["Customer Relations", "Territory Management", "Closing"]
            ],
            "Finance": [
                ["Financial Analysis", "Excel", "QuickBooks"],
                ["Accounting", "Tax Preparation", "Auditing"],
                ["Budgeting", "Forecasting", "SAP"],
                ["Investment Analysis", "Risk Management", "Bloomberg"]
            ],
            "Operations": [
                ["Project Management", "Process Improvement", "Lean"],
                ["Supply Chain", "Logistics", "ERP"],
                ["Quality Control", "Six Sigma", "Manufacturing"],
                ["Vendor Management", "Cost Control", "Analytics"]
            ]
        }
        
        # Generate sample employees
        sample_employees = [
            {
                "employee_id": "E001",
                "name": "John Doe",
                "department": "Engineering",
                "salary": 75000,
                "joining_date": "2023-01-15",
                "skills": ["Python", "MongoDB", "APIs"]
            },
            {
                "employee_id": "E002",
                "name": "Jane Smith",
                "department": "HR",
                "salary": 65000,
                "joining_date": "2023-02-20",
                "skills": ["Communication", "Leadership", "Excel"]
            },
            {
                "employee_id": "E003",
                "name": "Bob Johnson",
                "department": "Engineering",
                "salary": 85000,
                "joining_date": "2023-03-10",
                "skills": ["Java", "Spring", "MySQL"]
            },
            {
                "employee_id": "E004",
                "name": "Alice Brown",
                "department": "HR",
                "salary": 55000,
                "joining_date": "2023-04-05",
                "skills": ["Recruitment", "Training", "Excel"]
            },
            {
                "employee_id": "E005",
                "name": "Charlie Wilson",
                "department": "Engineering",
                "salary": 90000,
                "joining_date": "2023-01-08",
                "skills": ["Python", "React", "Node.js", "AWS"]
            },
            {
                "employee_id": "E006",
                "name": "Diana Garcia",
                "department": "Marketing",
                "salary": 62000,
                "joining_date": "2023-03-22",
                "skills": ["Digital Marketing", "SEO", "Analytics"]
            },
            {
                "employee_id": "E007",
                "name": "Edward Miller",
                "department": "Sales",
                "salary": 58000,
                "joining_date": "2023-02-14",
                "skills": ["CRM", "Lead Generation", "Negotiation"]
            },
            {
                "employee_id": "E008",
                "name": "Fiona Davis",
                "department": "Finance",
                "salary": 70000,
                "joining_date": "2023-01-30",
                "skills": ["Financial Analysis", "Excel", "QuickBooks"]
            },
            {
                "employee_id": "E009",
                "name": "George Martinez",
                "department": "Operations",
                "salary": 67000,
                "joining_date": "2023-04-18",
                "skills": ["Project Management", "Process Improvement", "Lean"]
            },
            {
                "employee_id": "E010",
                "name": "Helen Rodriguez",
                "department": "Engineering",
                "salary": 82000,
                "joining_date": "2023-02-28",
                "skills": ["Python", "Machine Learning", "TensorFlow"]
            },
            {
                "employee_id": "E011",
                "name": "Ian Thompson",
                "department": "Marketing",
                "salary": 59000,
                "joining_date": "2023-03-15",
                "skills": ["Content Marketing", "Social Media", "Copywriting"]
            },
            {
                "employee_id": "E012",
                "name": "Julia White",
                "department": "Sales",
                "salary": 61000,
                "joining_date": "2023-01-25",
                "skills": ["Account Management", "Presentations", "Salesforce"]
            },
            {
                "employee_id": "E013",
                "name": "Kevin Lee",
                "department": "Finance",
                "salary": 73000,
                "joining_date": "2023-04-02",
                "skills": ["Accounting", "Tax Preparation", "Auditing"]
            },
            {
                "employee_id": "E014",
                "name": "Lisa Anderson",
                "department": "HR",
                "salary": 68000,
                "joining_date": "2023-02-08",
                "skills": ["Employee Relations", "Payroll", "Benefits"]
            },
            {
                "employee_id": "E015",
                "name": "Michael Chen",
                "department": "Engineering",
                "salary": 88000,
                "joining_date": "2023-01-20",
                "skills": ["Go", "Kubernetes", "AWS"]
            },
            {
                "employee_id": "E016",
                "name": "Nancy Taylor",
                "department": "Operations",
                "salary": 64000,
                "joining_date": "2023-03-08",
                "skills": ["Supply Chain", "Logistics", "ERP"]
            },
            {
                "employee_id": "E017",
                "name": "Oliver Jackson",
                "department": "Marketing",
                "salary": 66000,
                "joining_date": "2023-04-12",
                "skills": ["Email Marketing", "CRM", "Adobe Creative"]
            },
            {
                "employee_id": "E018",
                "name": "Patricia Wilson",
                "department": "Sales",
                "salary": 63000,
                "joining_date": "2023-02-18",
                "skills": ["B2B Sales", "Cold Calling", "Pipeline Management"]
            },
            {
                "employee_id": "E019",
                "name": "Quinn Moore",
                "department": "Finance",
                "salary": 76000,
                "joining_date": "2023-03-28",
                "skills": ["Investment Analysis", "Risk Management", "Bloomberg"]
            },
            {
                "employee_id": "E020",
                "name": "Rachel Green",
                "department": "HR",
                "salary": 71000,
                "joining_date": "2023-01-12",
                "skills": ["Performance Management", "Coaching", "Analytics"]
            }
        ]
        
        return sample_employees
    
    def insert_sample_data(self, clear_existing: bool = False):
        """Insert sample data into MongoDB"""
        
        if not self.connect():
            return False
        
        try:
            # Create indexes
            self.create_indexes()
            
            # Clear existing data if requested
            if clear_existing:
                self.clear_existing_data()
            
            # Get sample employees
            employees = self.get_sample_employees()
            
            # Insert employees
            success_count = 0
            duplicate_count = 0
            
            print(f"\n📊 Inserting {len(employees)} sample employees...")
            
            for emp in employees:
                try:
                    result = self.collection.insert_one(emp)
                    if result.inserted_id:
                        print(f"✅ Created: {emp['employee_id']} - {emp['name']} ({emp['department']})")
                        success_count += 1
                except DuplicateKeyError:
                    print(f"⚠️ Duplicate: {emp['employee_id']} - {emp['name']} (already exists)")
                    duplicate_count += 1
                except Exception as e:
                    print(f"❌ Error inserting {emp['employee_id']}: {e}")
            
            print(f"\n📈 Summary:")
            print(f"✅ Successfully inserted: {success_count}")
            print(f"⚠️ Duplicates skipped: {duplicate_count}")
            print(f"❌ Errors: {len(employees) - success_count - duplicate_count}")
            
            return success_count > 0
            
        except Exception as e:
            print(f"❌ Error during data insertion: {e}")
            return False
        
        finally:
            if self.client:
                self.client.close()
    
    def show_collection_stats(self):
        """Show collection statistics"""
        if not self.connect():
            return
        
        try:
            # Get total count
            total_count = self.collection.count_documents({})
            print(f"📊 Total employees: {total_count}")
            
            # Get department statistics
            pipeline = [
                {"$group": {"_id": "$department", "count": {"$sum": 1}, "avg_salary": {"$avg": "$salary"}}},
                {"$sort": {"count": -1}}
            ]
            
            dept_stats = list(self.collection.aggregate(pipeline))
            
            print(f"\n📈 Department Statistics:")
            print(f"{'Department':<15} {'Count':<8} {'Avg Salary':<12}")
            print("-" * 40)
            
            for stat in dept_stats:
                dept = stat['_id']
                count = stat['count']
                avg_salary = stat['avg_salary']
                print(f"{dept:<15} {count:<8} ${avg_salary:<11,.0f}")
            
        except Exception as e:
            print(f"❌ Error getting statistics: {e}")
        
        finally:
            if self.client:
                self.client.close()
    
    def generate_json_file(self, filename: str = "sample_employees.json"):
        """Generate JSON file with sample data"""
        try:
            employees = self.get_sample_employees()
            
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(employees, f, indent=2, ensure_ascii=False)
            
            print(f"✅ Sample data exported to {filename}")
            print(f"📁 File contains {len(employees)} employee records")
            
        except Exception as e:
            print(f"❌ Error generating JSON file: {e}")

def main():
    """Main function"""
    inserter = SampleDataInserter()
    
    if len(sys.argv) > 1:
        command = sys.argv[1].lower()
        
        if command == "clear":
            print("🗑️ Clearing existing data and inserting fresh sample data...")
            inserter.insert_sample_data(clear_existing=True)
        elif command == "stats":
            print("📊 Showing collection statistics...")
            inserter.show_collection_stats()
        elif command == "json":
            print("📁 Generating JSON file with sample data...")
            inserter.generate_json_file()
        elif command == "help":
            print("📚 Available commands:")
            print("  python sample_data.py          - Insert sample data (skip duplicates)")
            print("  python sample_data.py clear    - Clear existing data and insert fresh")
            print("  python sample_data.py stats    - Show collection statistics")
            print("  python sample_data.py json     - Generate JSON file with sample data")
            print("  python sample_data.py help     - Show this help message")
        else:
            print(f"❌ Unknown command: {command}")
            print("Use 'python sample_data.py help' for available commands")
    else:
        print("📊 Inserting sample data (duplicates will be skipped)...")
        success = inserter.insert_sample_data(clear_existing=False)
        
        if success:
            print("\n📈 Showing updated statistics...")
            inserter.show_collection_stats()
        
        print(f"\n💡 Tip: Use 'python sample_data.py help' to see more options")

if __name__ == "__main__":
    main()