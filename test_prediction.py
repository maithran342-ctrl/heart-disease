import requests

session = requests.Session()

# 1. Register a user
print("Registering...")
res = session.post("http://localhost:5000/register", data={"username": "testuser_mc3", "password": "password"})

# 2. Login
print("Logging in...")
res = session.post("http://localhost:5000/login", data={"username": "testuser_mc3", "password": "password"})

# 3. Post a prediction
print("Posting prediction...")
data = {
    "age": 65, "sex": 1, "cp": 0, "trestbps": 140, "chol": 240, 
    "fbs": 1, "restecg": 1, "thalach": 120, "exang": 1, 
    "oldpeak": 2.5, "slope": 2, "ca": 2, "thal": 2
}
res = session.post("http://localhost:5000/predict", data=data)

# Print specific lines of interest from result.html
print("Result page output:")
for line in res.text.split("\n"):
    line = line.strip()
    if any(keyword in line for keyword in ["Risk Detected", "Detected Disease:", "Recommendation"]):
        print(line)
