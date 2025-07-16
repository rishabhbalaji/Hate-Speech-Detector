# External library imports
import os
import datetime
from pathlib import Path
from typing import Optional
from contextlib import asynccontextmanager
from dotenv import load_dotenv
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware

# Application imports
from utils.database import Database
from utils.iam import IAM
from utils.api import router as iam_router, get_iam
from history.history import History
from history.api import router as history_router, set_history_manager

# --- Model and Model API Imports ---
from models.sklearn_model import SklearnModel
from models.hf_generative import HuggingFaceGenerative
from models.api import (
    hf_generative_router, set_hf_generative_model,
    sklearn_router, set_sklearn_model
)

# Globa variables
db_connection               : Optional[Database]              = None
iam_instance                : Optional[IAM]                   = None
history_manager_instance    : Optional[History]               = None
sklearn_model_instance      : Optional[SklearnModel]          = None
hf_generative_model_instance: Optional[HuggingFaceGenerative] = None

# --- Application Lifespan (Startup/Shutdown) ---
@asynccontextmanager
async def lifespan(app: FastAPI):
    '''
    Sets up all the application ready for use

    Input args:
    - app (FastAPI) : App 
    
    Return:
    - None
    '''
    # Setting the global variables
    global db_connection, iam_instance, history_manager_instance, sklearn_model_instance, hf_generative_model_instance

    # Notifying user that application is starting up 
    print(f"[{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Application starting up...")
    
    # Performing the start up logic
    try:
        
        # Identifying root of the project and identify the credentials files
        project_root = Path(__file__).resolve().parent
        load_dotenv(dotenv_path=project_root / 'credentials.env')

        # Extracting the connection string and password
        db_password        = os.getenv('DB_PASSWORD')
        db_string_template = os.getenv('DB_STRING')

        # Check - Has both the password and string been located?
        if not db_password or not db_string_template:
            raise ValueError('DB credentials not found.')
        
        # Performing connection to the database
        db_connection_string = db_string_template.replace('<db_password>', db_password)
        db_connection        = Database(connection_string = db_connection_string, db_name = os.getenv('DB_NAME', 'Hate_App'))
        print('Database connection established.')

        # Connecting the AIM and history object
        iam_instance             = IAM(db=db_connection)
        history_manager_instance = History(db_connection = db_connection, collection_name = os.getenv('PREDICTIONS_COLLECTION', 'predictions'))
        print('IAM and History managers initialized.')

        # Load the SKlearn model
        sklearn_model_path     = 'models_state/LR_English_TFIDF_TM_20250629.joblib'
        sklearn_model_instance = SklearnModel(name = 'Logistic Regression')

        # Injecting the Sklearn Model
        sklearn_model_instance.load(model_path = sklearn_model_path)
        set_sklearn_model(sklearn_model_instance) 
        print(f"Sklearn model '{sklearn_model_instance.name}' loaded from {sklearn_model_path} and injected.")

        # Loading and injecting HuggingFace model
        hf_generative_model_instance = HuggingFaceGenerative(use_local_models=True, local_models_dir='./models_state')
        set_hf_generative_model(hf_generative_model_instance) 
        print(f"HuggingFace model '{hf_generative_model_instance.name}' loaded and injected.")
        
        # Inection IAM instance
        set_history_manager(history_manager_instance)
        app.dependency_overrides[get_iam] = lambda: iam_instance
        print("Dependencies injected into API routers.")

        # Check - Have local files been downloaded?
        hf_generative_model_path = './models/models_state/generative'
        if not os.path.isdir(hf_generative_model_path):
            print('---' * 20)
            print(f"ERROR: Generative model files not found at '{hf_generative_model_path}'")
            print("Please run the download script to get the required files:")
            print("\n    python models/download_hf_generative.py\n")
            print('---' * 20)
        
            # Using sys.exit() might be better here, but raising an error works too
            raise FileNotFoundError('Essential model files are missing. Application cannot start.')

    # Exception - Something when wrong in start-up
    except Exception as e:
        print(f"CRITICAL: Application startup failed: {e}")
        raise RuntimeError(f"Failed to initialize essential services: {e}") from e

    # Yielding control of the API
    yield

    # Check down logic
    print(f"[{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Application shutting down...")
    if db_connection:
        db_connection.close_connection()
        print("Database connection closed.")

# FastAPI application
app = FastAPI(
    title       = 'Hate Speech Detection API',
    description = 'Provides access to multiple hate speech detection models.',
    version     = '2.0.0',
    lifespan    = lifespan
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins     = ['http://localhost:5173'],
    allow_credentials = True,
    allow_methods     = ["*"],
    allow_headers     = ["*"],
)

# API router
app.include_router(iam_router, tags = ['IAM Authentication'])
app.include_router(history_router, tags = ['Predictions History'])

# Add the Sklearn model router
app.include_router(
    sklearn_router,
    prefix = '/sklearn',
    tags   = ['Sklearn Model']
)

# Add the HuggingFace model router
app.include_router(
    hf_generative_router,
    prefix = '/hf_generative', 
    tags   = ['HuggingFace Generative Model']
)