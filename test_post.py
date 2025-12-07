import requests

url = 'http://127.0.0.1:5000/students/postdata'

my_data = {
    "student_id": 127456,
    "student_name": "TestUserABC"
}

response = requests.post(url, json=my_data)

print ("Status Code:", response.status_code)
print("Response:", response.json())