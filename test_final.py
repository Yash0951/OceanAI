import requests

# Test login first
login_response = requests.post('http://localhost:8004/login', json={'username':'test','password':'test123'})
token = login_response.json()['access_token']
print('✅ Login successful')

# Test content generation on project 9
headers = {'Authorization': f'Bearer {token}'}
gen_response = requests.post('http://localhost:8004/generate/9', headers=headers)
print(f'Generation status: {gen_response.status_code}')
print(f'Generation response: {gen_response.text}')

# Get project details to see generated content
project_response = requests.get('http://localhost:8004/projects/9', headers=headers)
project_data = project_response.json()
print(f'Project has {len(project_data["content_blocks"])} blocks')
for block in project_data['content_blocks']:
    print(f'{block["title"]}: {"Generated" if block["original_text"] else "Empty"}')
    if block["original_text"]:
        print(f'  Preview: {block["original_text"][:100]}...')

# Test refinement if content exists
if project_data['content_blocks'] and project_data['content_blocks'][0]['original_text']:
    first_block = project_data['content_blocks'][0]
    refine_response = requests.post(f'http://localhost:8004/refine/{first_block["id"]}', 
                                    json={'prompt': 'make it shorter'}, headers=headers)
    print(f'Refinement status: {refine_response.status_code}')
    if refine_response.status_code == 200:
        result = refine_response.json()
        print(f'Refined text: {result["refined_text"][:100]}...')

# Test export
export_response = requests.get('http://localhost:8004/export/9', headers=headers)
print(f'Export status: {export_response.status_code}')
if export_response.status_code == 200:
    content_type = export_response.headers.get('content-type', '')
    file_size = len(export_response.content)
    print(f'Export successful! Content-Type: {content_type}, Size: {file_size} bytes')
    # Save file
    with open('test_document.docx', 'wb') as f:
        f.write(export_response.content)
    print('Document saved as test_document.docx')
else:
    print(f'Export failed: {export_response.text}')