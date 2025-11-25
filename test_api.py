import requests
import json
import time

# Base URL for the API
BASE_URL = "http://localhost:8004"

def test_registration():
    """Test user registration endpoint"""
    print("\n📝 Testing User Registration...")
    
    test_user = {
        "username": "testuser",
        "password": "testpassword123"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/register", json=test_user)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print("✅ Registration successful!")
            print(f"Token received: {data['access_token'][:20]}...")
            return data['access_token']
        elif response.status_code == 400:
            print("ℹ️  User already exists, trying login...")
            return test_login()
        else:
            print(f"❌ Registration failed: {response.text}")
            return None
    except Exception as e:
        print(f"❌ Registration error: {e}")
        return None

def test_login():
    """Test user login endpoint"""
    print("\n🔐 Testing User Login...")
    
    test_user = {
        "username": "testuser",
        "password": "testpassword123"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/login", json=test_user)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print("✅ Login successful!")
            print(f"Token received: {data['access_token'][:20]}...")
            return data['access_token']
        else:
            print(f"❌ Login failed: {response.text}")
            return None
    except Exception as e:
        print(f"❌ Login error: {e}")
        return None

def test_get_projects(token):
    """Test getting user projects"""
    print("\n📋 Testing Get Projects...")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    try:
        response = requests.get(f"{BASE_URL}/projects", headers=headers)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Projects retrieved: {len(data)} projects")
            for project in data:
                print(f"  - {project['title']} ({project['type']})")
            return data
        else:
            print(f"❌ Get projects failed: {response.text}")
            return []
    except Exception as e:
        print(f"❌ Get projects error: {e}")
        return []

def test_create_project(token, project_type="docx"):
    """Test creating a new project"""
    print(f"\n➕ Testing Create {project_type.upper()} Project...")
    
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    
    if project_type == "docx":
        project_data = {
            "title": "Test Document",
            "type": "docx",
            "headers": ["Introduction", "Methodology", "Results", "Conclusion"]
        }
    else:
        project_data = {
            "title": "Test Presentation",
            "type": "pptx",
            "slide_titles": ["Title Slide", "Overview", "Key Points", "Summary"]
        }
    
    try:
        response = requests.post(f"{BASE_URL}/projects", json=project_data, headers=headers)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Project created: {data['title']} (ID: {data['id']})")
            return data['id']
        else:
            print(f"❌ Create project failed: {response.text}")
            return None
    except Exception as e:
        print(f"❌ Create project error: {e}")
        return None

def test_get_project_details(token, project_id):
    """Test getting project details"""
    print(f"\n📖 Testing Get Project Details (ID: {project_id})...")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    try:
        response = requests.get(f"{BASE_URL}/projects/{project_id}", headers=headers)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Project details retrieved: {data['title']}")
            print(f"  Type: {data['type']}")
            print(f"  Content blocks: {len(data['content_blocks'])}")
            for block in data['content_blocks']:
                print(f"    - {block['title']}: {block['original_text'][:50]}...")
            return data
        else:
            print(f"❌ Get project details failed: {response.text}")
            return None
    except Exception as e:
        print(f"❌ Get project details error: {e}")
        return None

def test_generate_content(token, project_id):
    """Test AI content generation"""
    print(f"\n🤖 Testing Generate Content (Project ID: {project_id})...")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    try:
        response = requests.post(f"{BASE_URL}/generate/{project_id}", headers=headers)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print("✅ Content generated successfully!")
            return True
        else:
            print(f"❌ Content generation failed: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Content generation error: {e}")
        return False

def test_refine_content(token, block_id):
    """Test content refinement"""
    print(f"\n✨ Testing Refine Content (Block ID: {block_id})...")
    
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    
    refine_data = {
        "prompt": "make it shorter and more concise"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/refine/{block_id}", json=refine_data, headers=headers)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print("✅ Content refined successfully!")
            print(f"Refined text preview: {data['refined_text'][:100]}...")
            return True
        else:
            print(f"❌ Content refinement failed: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Content refinement error: {e}")
        return False

def test_export_project(token, project_id, project_type):
    """Test project export"""
    print(f"\n📤 Testing Export Project (ID: {project_id}, Type: {project_type})...")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    try:
        response = requests.get(f"{BASE_URL}/export/{project_id}", headers=headers)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            # Check if we got a file response
            content_type = response.headers.get('content-type', '')
            content_disposition = response.headers.get('content-disposition', '')
            
            if 'application/vnd.openxmlformats' in content_type:
                print("✅ Project exported successfully!")
                print(f"  Content-Type: {content_type}")
                print(f"  Content-Disposition: {content_disposition}")
                print(f"  File size: {len(response.content)} bytes")
                return True
            else:
                print(f"❌ Unexpected response format: {content_type}")
                return False
        else:
            print(f"❌ Export failed: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Export error: {e}")
        return False

def main():
    """Main test function"""
    print("🚀 Starting AI Document Authoring Platform API Tests")
    print("=" * 60)
    
    # Test 1: Registration/Login
    token = test_registration()
    if not token:
        print("❌ Cannot proceed without authentication token")
        return
    
    # Test 2: Get projects (should be empty initially)
    projects = test_get_projects(token)
    
    # Test 3: Create document project
    doc_project_id = test_create_project(token, "docx")
    
    # Test 4: Create presentation project
    ppt_project_id = test_create_project(token, "pptx")
    
    # Test 5: Get updated projects list
    projects = test_get_projects(token)
    
    if doc_project_id:
        # Test 6: Get project details
        project_details = test_get_project_details(token, doc_project_id)
        
        # Test 7: Generate content
        if test_generate_content(token, doc_project_id):
            # Refresh project details after generation
            project_details = test_get_project_details(token, doc_project_id)
            
            # Test 8: Refine content (if we have content blocks)
            if project_details and project_details['content_blocks']:
                first_block = project_details['content_blocks'][0]
                if first_block['original_text']:
                    test_refine_content(token, first_block['id'])
    
    # Test 9: Export projects
    if doc_project_id:
        test_export_project(token, doc_project_id, "docx")
    
    if ppt_project_id:
        test_export_project(token, ppt_project_id, "pptx")
    
    print("\n" + "=" * 60)
    print("✅ All API tests completed!")
    print(f"🌐 Access the application at: http://localhost:8000/static/index.html")
    print("🔑 Use username: testuser, password: testpassword123")

if __name__ == "__main__":
    main()