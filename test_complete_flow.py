import requests
import json

# Base URL for the API
BASE_URL = "http://localhost:8004"

def test_complete_flow():
    """Test the complete flow with a single project"""
    print("🚀 Testing Complete AI Document Authoring Flow")
    print("=" * 60)
    
    # Step 1: Login
    print("\n🔐 Step 1: User Login...")
    login_data = {
        "username": "testuser",
        "password": "testpassword123"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/login", json=login_data)
        if response.status_code == 200:
            token = response.json()['access_token']
            print("✅ Login successful!")
        else:
            print(f"❌ Login failed: {response.text}")
            return
    except Exception as e:
        print(f"❌ Login error: {e}")
        return
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # Step 2: Create a document project
    print("\n📄 Step 2: Creating Document Project...")
    project_data = {
        "title": "AI Testing Document",
        "type": "docx",
        "headers": ["Introduction", "Methodology", "Results", "Conclusion"]
    }
    
    try:
        response = requests.post(f"{BASE_URL}/projects", json=project_data, headers=headers)
        if response.status_code == 200:
            project = response.json()
            project_id = project['id']
            print(f"✅ Document project created: {project['title']} (ID: {project_id})")
        else:
            print(f"❌ Project creation failed: {response.text}")
            return
    except Exception as e:
        print(f"❌ Project creation error: {e}")
        return
    
    # Step 3: Get project details
    print("\n📋 Step 3: Getting Project Details...")
    try:
        response = requests.get(f"{BASE_URL}/projects/{project_id}", headers=headers)
        if response.status_code == 200:
            project_details = response.json()
            print(f"✅ Project details retrieved: {len(project_details['content_blocks'])} sections")
            for i, block in enumerate(project_details['content_blocks']):
                print(f"  {i+1}. {block['title']}: {'Generated' if block['original_text'] else 'Empty'}")
        else:
            print(f"❌ Get project details failed: {response.text}")
            return
    except Exception as e:
        print(f"❌ Get project details error: {e}")
        return
    
    # Step 4: Generate AI content
    print("\n🤖 Step 4: Generating AI Content...")
    try:
        response = requests.post(f"{BASE_URL}/generate/{project_id}", headers=headers)
        if response.status_code == 200:
            print("✅ AI content generated successfully!")
            
            # Get updated project details
            response = requests.get(f"{BASE_URL}/projects/{project_id}", headers=headers)
            if response.status_code == 200:
                project_details = response.json()
                print("Generated content preview:")
                for block in project_details['content_blocks']:
                    preview = block['original_text'][:100] + "..." if len(block['original_text']) > 100 else block['original_text']
                    print(f"  {block['title']}: {preview}")
        else:
            print(f"❌ Content generation failed: {response.text}")
            return
    except Exception as e:
        print(f"❌ Content generation error: {e}")
        return
    
    # Step 5: Refine content
    print("\n✨ Step 5: Refining Content...")
    if project_details['content_blocks']:
        first_block = project_details['content_blocks'][0]
        block_id = first_block['id']
        
        refine_data = {
            "prompt": "make it shorter and more professional"
        }
        
        try:
            response = requests.post(f"{BASE_URL}/refine/{block_id}", json=refine_data, headers=headers)
            if response.status_code == 200:
                result = response.json()
                print("✅ Content refined successfully!")
                print(f"Original: {first_block['original_text'][:100]}...")
                print(f"Refined: {result['refined_text'][:100]}...")
            else:
                print(f"❌ Content refinement failed: {response.text}")
        except Exception as e:
            print(f"❌ Content refinement error: {e}")
    
    # Step 6: Export document
    print("\n📤 Step 6: Exporting Document...")
    try:
        response = requests.get(f"{BASE_URL}/export/{project_id}", headers=headers)
        if response.status_code == 200:
            content_type = response.headers.get('content-type', '')
            content_disposition = response.headers.get('content-disposition', '')
            file_size = len(response.content)
            
            print("✅ Document exported successfully!")
            print(f"  Content-Type: {content_type}")
            print(f"  Content-Disposition: {content_disposition}")
            print(f"  File size: {file_size} bytes")
            
            # Save the file locally for verification
            filename = "AI_Testing_Document.docx"
            with open(filename, 'wb') as f:
                f.write(response.content)
            print(f"  File saved as: {filename}")
        else:
            print(f"❌ Export failed: {response.text}")
    except Exception as e:
        print(f"❌ Export error: {e}")
    
    print("\n" + "=" * 60)
    print("✅ Complete flow test finished!")
    print(f"🌐 Access the application at: http://localhost:8004/static/index.html")

if __name__ == "__main__":
    test_complete_flow()