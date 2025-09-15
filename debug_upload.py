import streamlit as st
import requests

st.title("Debugging document upload with authors field...")

# Make sure your FastAPI server is running
FASTAPI_URL = "http://127.0.0.1:8002/documents/upload"
AUTH_TOKEN = "Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJyYXNpa0BnbWFpbC5jb20iLCJleHAiOjE3NTQzMTMyMTF9.0t7hEOsR6h4EIFB25xxzVG0emJHMhAmpf1e7V6FRADM"

# Example document data
data = {
    'folder_id': '77f47987-e906-47bd-bf33-6c1e1b8e3a51',
    'document_name': 'debug_test.pdf',
    'business_id': 'test_business',
    'authors': ['rashik', 'keshar', 'ashok'],
    'supervisor': ['ashok sir', 'dr smith', 'prof jones'],
    'keywords': ['apple', 'iphone', 'LMao', 'GG'],
    'published_date': '2024-09-08',
    'published_by_email': 'debug@test.com'
}

uploaded_file = st.file_uploader("Upload a file", type=["pdf"])
if uploaded_file:
    files = {'file': (uploaded_file.name, uploaded_file.getvalue(), 'application/pdf')}

    # Convert lists into multiple entries for the same key
    form_data = [
        ('folder_id', data['folder_id']),
        ('document_name', data['document_name']),
        ('business_id', data['business_id']),
        ('published_date', data['published_date']),
        ('published_by_email', data['published_by_email']),
    ]

    # Add multiple entries for list fields
    for author in data['authors']:
        form_data.append(('authors', author))
    for supervisor in data['supervisor']:
        form_data.append(('supervisor', supervisor))
    for keyword in data['keywords']:
        form_data.append(('keywords', keyword))

    headers = {"Authorization": AUTH_TOKEN}

    st.write("=== UPLOAD TEST ===")
    st.write("URL:", FASTAPI_URL)
    st.write("Form Data:", form_data)
    st.write("Files:", files)
    st.write("Headers:", headers)

    # Send POST request
    response = requests.post(FASTAPI_URL, data=form_data, files=files, headers=headers)

    st.write("=== RESPONSE ===")
    st.write("Status Code:", response.status_code)
    st.write("Response Headers:", dict(response.headers))
    st.write("Response Text:", response.text)

    if response.status_code == 200:
        st.success("✅ Upload succeeded!")
    else:
        st.error(f"❌ Upload failed with status {response.status_code}")

st.write("================================================================================")
st.write("Debug test completed!")

