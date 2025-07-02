# Importing the models
from models.sklearn_model import SklearnModel

# Importing database functionality
from utils.database  import Database

# Importing IAM functionality
from utils.iam import IAM
from utils.user import User
#comment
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
db_string   = os.getenv('DB_STRING')
print(db_password)

# Putting the password in the string
db_string = db_string.replace('<db_password>', db_password)

# Name of my database
db_name = 'Hate_App'
    
# Creating the database object
db = Database(connection_string = db_string, db_name = db_name)

# Creating the AIM object
iam = IAM(db = db)

# Establishing the API
app = FastAPI(
    title       =  'Hate Speech Detection for Educatgion',
    description =  'API module for the app',
    version     =  '1.0.0',
)

# Pydantic model for the User response (what we send back to the GUI)
class UserResponse(BaseModel):
    '''
    It performs data validation between
    Pydantic
    '''
    username  : str                   # Username (mandatory)
    admin     : bool                  # Whether user in an admin (mandatory)
    full_name : Optional[str] = None  # First name of user (optional)
    last_name : Optional[str] = None  # Last name of user (optional) 


class Token(BaseModel):
    '''
    Simple access token. N.B - This is not
    a real token
    '''
    access_token : str
    token_type   : str = 'bearer'

@app.post('/token', response_model = Token)
async def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends()):
    '''
    Authenticates a user and returns an access token.
    This endpoint is designed to be compatible with OAuth2 password flow.
    
    Input args:
    - form_data : Information from the JS application
    '''
    # Extracting the candidate username and password
    username = form_data.username
    password = form_data.password

    # Checking usernamne and password (to see if it meets requirements)
    if not iam.check_user(username = username, password = password):
        raise HTTPException(
            status_code = status.HTTP_401_UNAUTHORIZED,
            detail      = 'Incorrect username or password',
            headers     = {'WWW-Authenticate': 'Bearer'},
        )

    # Else, logging user in
    user = iam.get_user(username = username)
    if not user:
        raise HTTPException(
            status_code = status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail      = 'User found during verification but not during login. Internal error.',
        )

    # Passing username as an access token
    access_token = username
    return {'access_token': access_token, 'token_type': 'bearer'}



@app.get('/users/me', response_model = UserResponse)
async def read_users_me(current_user: str = Depends(iam.get_user)):
    '''
    Retrieves information about the currently authenticated user.
    This endpoint is protected and requires a valid token.
    
    Input args:
    - current_user (str) : Logged in user
    '''
    # Excepting when user is not logged in
    if not current_user:
        raise HTTPException(
            status_code = status.HTTP_401_UNAUTHORIZED,
            detail      = 'Could not validate credentials',
            headers     = {'WWW-Authenticate': 'Bearer'},
        )
    # Else, returning the user as a dictionary.
    return current_user.to_dict()

# Example of a protected endpoint
@app.get('/protected_data')
async def get_protected_data(current_user: str = Depends(iam.get_user)):
    '''
    Retrieves protected information about the user. This indicates
    that a login has taken place

    Input args:
    - current_user (str) : Username / access token of user
    '''
    # Checking if user is logged in
    if not current_user:
        raise HTTPException(
            status_code = status.HTTP_401_UNAUTHORIZED,
            detail      = 'Not authenticated',
            headers     = {'WWW-Authenticate': 'Bearer'},
        )
    # Returning the user
    return {"message": f"Hello, {current_user.username}! This is protected data."}



origins = [
    "http://localhost:5173",  # Your React app's development # changed 3000 to 5173
    # Add other origins where your React app might be hosted in production
    "http://your-production-react-app.com",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)