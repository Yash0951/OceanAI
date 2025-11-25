import requests

# Login and get token
login_response = requests.post('http://localhost:8004/login', json={'username':'testuser3','password':'test123'})
token = login_response.json()['access_token']
headers = {'Authorization': f'Bearer {token}'}

# Create a presentation project
project_data = {
    'title': 'Test Presentation',
    'type': 'pptx',
    'slide_titles': ['Introduction', 'Main Points', 'Conclusion']
}
response = requests.post('http://localhost:8004/projects', json=project_data, headers=headers)
project = response.json()
project_id = project['id']
print(f'✅ Presentation created: {project["title"]} (ID: {project_id})')

# Generate content
requests.post(f'http://localhost:8004/generate/{project_id}', headers=headers)
print('✅ Content generated')

# Export presentation
export_response = requests.get(f'http://localhost:8004/export/{project_id}', headers=headers)
if export_response.status_code == 200:
    with open('test_presentation.pptx', 'wb') as f:
        f.write(export_response.content)
    print(f'✅ Presentation exported: {len(export_response.content)} bytes')
else:
    print('❌ Export failed')