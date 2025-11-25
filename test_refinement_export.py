import requests

# Login and get token
login_response = requests.post('http://localhost:8004/login', json={'username':'testuser3','password':'test123'})
token = login_response.json()['access_token']
headers = {'Authorization': f'Bearer {token}'}

# Get project 10 details
response = requests.get('http://localhost:8004/projects/10', headers=headers)
project_data = response.json()
print('Project:', project_data['title'])
print('Blocks:', len(project_data['content_blocks']))

# Check if content is generated
for i, block in enumerate(project_data['content_blocks']):
    print(f'{i+1}. {block["title"]}: {"Generated" if block["original_text"] else "Empty"}')
    if block['original_text']:
        print(f'   Content: {block["original_text"][:80]}...')
        
        # Test refinement
        print('   Testing refinement...')
        refine_response = requests.post(f'http://localhost:8004/refine/{block["id"]}', 
                                       json={'prompt': 'make it shorter'}, headers=headers)
        print(f'   Refinement status: {refine_response.status_code}')
        if refine_response.status_code == 200:
            refined_text = refine_response.json()['refined_text']
            print(f'   Refined: {refined_text[:80]}...')
        break

# Test export
print("\nTesting export...")
export_response = requests.get('http://localhost:8004/export/10', headers=headers)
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