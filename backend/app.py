# app.py

# Importing the models
from models.sklearn_model import SklearnModel

# Importing database functionality
from utils.database import Database

# Importing IAM functionality
from utils.iam import IAM
from utils.user import User

# Importing FastAPI functionality
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel
from typing import Optional

# Functionality to determine environment variables
import os
import sys
from dotenv import load_dotenv
from pathlib import Path

# CORS configuration for your React GUI
from fastapi.middleware.cors import CORSMiddleware

# Import your IAM API router
from utils.api import router as iam_router, get_iam 

# Path of the model
path_model = 'models_state/LR_English_TFIDF_TM_20250629.joblib'

# Creating the model
model = SklearnModel(name = 'Logistic Regression')
model.load(model_path = path_model)

# Establishing a connection to the database
# Constructin the path of the environment variable
dotenv_path = 'credentials.env'

# Connecting to the correct environment path
load_dotenv(dotenv_path = dotenv_path)

# Retrieving properties of username
db_password = os.getenv('DB_PASSWORD')
db_string = os.getenv('DB_STRING')

# Putting the password in the string
db_string = db_string.replace('<db_password>', db_password)

# Name of my database
db_name = 'Hate_App'

# Creating the database object
db = Database(connection_string = db_string, db_name = db_name)

# Creating the IAM object
iam = IAM(db = db)

# Establishing the API
app = FastAPI(
    title       = 'Hate Speech Detection for Education',
    description = 'API module for the app',
    version     = '1.0.0',
)

# Override the get_iam dependency in the router to use the global iam instance
iam_router.dependencies.insert(0, Depends(lambda: iam))

# Include your IAM API router
app.include_router(iam_router, tags = ['IAM'])


origins = [
    "http://localhost:5173",  # Your React app's development # changed 3000 to 5173
    # Add other origins where your React app might be hosted in production
    "http://your-production-react-app.com", # Placeholder, replace with your actual production URL
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# You can add other routes specific to your model here, for example:
@app.post('/predict')
async def predict_hate_speech(text: str, current_user: User = Depends(iam_router.dependencies[0])): # Example of reusing the current_user dependency
    # In a real app, you'd probably use a Pydantic model for the request body
    # and might have more sophisticated authorization (e.g., admin only)
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail='Authentication required to use prediction service.',
        )
    prediction = model.predict(text)
    return {"text": text, "prediction": prediction}