import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
import pickle
import os

def main():
    # Load dataset
    data_path = "heart.csv"
    if not os.path.exists(data_path):
        print(f"Error: Dataset {data_path} not found.")
        return

    df = pd.read_csv(data_path)

    # Features and Target
    X = df.drop("target", axis=1)
    y = df["target"]

    # Split into train and test
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # Initialize model
    rf_model = RandomForestClassifier(n_estimators=100, random_state=42)
    
    # Train model
    rf_model.fit(X_train, y_train)

    # Save the model
    with open("model.pkl", "wb") as file:
        pickle.dump(rf_model, file)
        
    print("Model trained and saved as model.pkl successfully!")

if __name__ == "__main__":
    main()
