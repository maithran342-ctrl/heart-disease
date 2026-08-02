import pandas as pd
import numpy as np

# create a larger balanced dataset with random values
num_samples = 300
np.random.seed(0)

cols=['age','sex','cp','trestbps','chol','fbs','restecg','thalach','exang','oldpeak','slope','ca','thal','target']

data = []
for i in range(num_samples):
    age = np.random.randint(29, 77)
    sex = np.random.randint(0, 2)
    cp = np.random.randint(0, 4)
    trestbps = np.random.randint(94, 200)
    chol = np.random.randint(126, 564)
    fbs = np.random.randint(0, 2)
    restecg = np.random.randint(0, 2)
    thalach = np.random.randint(71, 202)
    exang = np.random.randint(0, 2)
    oldpeak = round(np.random.rand() * 6.2, 1)
    slope = np.random.randint(0, 3)
    ca = np.random.randint(0, 4)
    thal = np.random.randint(0, 3)
    target = np.random.randint(0, 6) # 0 to 5 for 6 classes
    data.append([age, sex, cp, trestbps, chol, fbs, restecg, thalach, exang, oldpeak, slope, ca, thal, target])

# ensure all classes exist
for class_idx in range(6):
    if not any(row[-1] == class_idx for row in data):
        data[class_idx][-1] = class_idx


df = pd.DataFrame(data, columns=cols)
df.to_csv('heart.csv', index=False)
print('heart.csv created with 6 target classes')
