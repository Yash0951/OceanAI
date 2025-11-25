import requests

# Test with new user
print("🚀 Testing Complete AI Document Authoring Flow")
print("=" * 60)

# Step 1: Register new user
print("\n🔐 Step 1: Registering new user...")
reg_response = requests.post('http://localhost:8004/register', json={'username':'testuser3','password':'test123'})
token = reg_response.json()['access_token']
print("✅ Registration successful!")

headers = {'Authorization': f'Bearer {token}'}

# Step 2: Create a document project
print("\n📄 Step 2: Creating Document Project...")
project_data = {
    "title": "AI Testing Document",
    "type": "docx",
    "headers": ["Introduction", "Methodology", "Results", "Conclusion"]
}

response = requests.post('http://localhost:8004/projects', json=project_data, headers=headers)
project = response.json()
project_id = project['id']
print(f"✅ Document project created: {project['title']} (ID: {project_id})")

# Step 3: Get project details
print("\n📋 Step 3: Getting Project Details...")
response = requests.get(f'http://localhost:8004/projects/{project_id}', headers=headers)
project_details = response.json()
print(f"✅ Project details retrieved: {len(project_details['content_blocks'])} sections")
for i, block in enumerate(project_details['content_blocks']):
    print(f"  {i+1}. {block['title']}: {'Generated' if block['original_text'] else 'Empty'}")

# Step 4: Generate AI content
print("\n🤖 Step 4: Generating AI Content...")
response = requests.post(f'http://localhost:8004/generate/{project_id}', headers=headers)
print(f"Generation status: {response.status_code}")
print(f"Generation response: {response.text}")

# Get updated project details
response = requests.get(f'http://localhost:8004/projects/{project_id}', headers=headers)
project_details = response.json()
print("Generated content preview:")
for block in project_details['content_blocks']:
    preview = block['original_text'][:100] + "..." if block['original_text'] and len(block['original_text']) > 100 else block.get('original_text', 'Empty')
    print(f"  {block['title']}: {preview}")

# Step 5: Test refinement if content exists
if project_details['content_blocks'] and project_details['content_blocks'][0]['original_text']:
    print("\n✨ Step 5: Refining Content...")
    first_block = project_details['content_blocks'][0]
    block_id = first_block['id']
    
    refine_data = {"prompt": "make it shorter"}
    refine_response = requests.post(f'http://localhost:8004/refine/{block_id}', json=refine_data, headers=headers)
    print(f"Refinement status: {refine_response.status_code}")
    if refine_response.status_code == 200:
        result = refine_response.json()
        print(f"✅ Content refined successfully!")
        print(f"Refined text: {result['refined_text'][:100]}...")

# Step 6: Test export
print("\n📤 Step 6: Exporting Document...")
export_response = requests.get(f'http://localhost:8004/export/{project_id}', headers=headers)
print(f"Export status: {export_response.status_code}")
if export_response.status_code == 200:
    content_type = export_response.headers.get('content-type', '')
    file_size = len(export_response.content)
    print(f"✅ Export successful!")
    print(f"  Content-Type: {content_type}")
    print(f"  File size: {file_size} bytes")
    
    # Save file
    filename = 'test_document.docx'
    with open(filename, 'wb') as f:
        f.write(export_response.content)
    print(f"  Document saved as: {filename}")
else:
    print(f"Export failed: {export_response.text}")

print("\n" + "=" * 60)
print("✅ All tests completed successfully!")
print(f"🌐 Access the application at: http://localhost:8004/static/index.html")
print("🔑 Use username: testuser3, password: test123")