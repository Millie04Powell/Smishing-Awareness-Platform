import pandas as pd
import joblib

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

#testing metrixs
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_score, recall_score, confusion_matrix

#load dataset
df = pd.read_csv("static/sms_dataset.csv")

df.columns = df.columns.str.strip()
df["Label"] = df["Label"].str.strip().str.lower()

X = df["Messages"].str.lower()
y = df["Label"].map({"ham": 0, "spam": 1})

#Split data 
X_train, X_test, y_train, y_test = train_test_split (
    X, y, test_size=0.2, random_state=42
)

#Vectorizer
vectorizer = TfidfVectorizer(
    ngram_range=(1,2),
    max_features=5000,
    stop_words='english'
)

#Fit only on training data 
X_train_vec = vectorizer.fit_transform(X_train)
X_test_vec = vectorizer.transform(X_test)


#Model training 
model = LogisticRegression(class_weight='balanced', max_iter=1000)
model.fit(X_train_vec, y_train)

#Predictions
y_pred = model.predict(X_test_vec)

#Evaluation
print("Accuracy:", accuracy_score(y_test, y_pred))
print("Precision:", precision_score(y_test, y_pred))
print("Recall:", recall_score(y_test, y_pred))
print("Confusion Matrix:\n", confusion_matrix(y_test, y_pred))

#Retrain on FULL dataset 
X_full_vec = vectorizer.fit_transform(X)
model.fit(X_full_vec, y)

#Save model
joblib.dump(model,"sms_model.pkl")
joblib.dump(vectorizer, "vectorizer.pkl")

print("Training Complete")