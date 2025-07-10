# Importing the models
from models.sklearn_model import SklearnModel
 
# Importing database functionality
from utils.database import Database
 
# Importing IAM functionality
from utils.iam import IAM
from utils.user import User
 
# Importing FastAPI functionality
from fastapi import FastAPI, Depends, HTTPException, status
from pydantic import BaseModel, Field
from typing import Optional, List
 
# Functionality to determine environment variables
import os
from dotenv import load_dotenv
from pathlib import Path
from contextlib import asynccontextmanager
 
# CORS configuration for your React GUI
from fastapi.middleware.cors import CORSMiddleware
import datetime
from history.history import History
 
# IAM router
from utils.api import router as iam_router, get_iam, get_current_user
 
# Import the History API router and its setter from history/api.py
from history.api import router as history_router, set_history_manager
 
# Global variables
db_connection            : Optional[Database]     = None
iam_instance             : Optional[IAM]          = None
history_manager_instance : Optional[History]      = None
model_instance           : Optional[SklearnModel] = None
 
 
# Start up / shut down
@asynccontextmanager
async def lifespan(app: FastAPI):
    '''
    Context manager to handle application startup and shutdown events.
    Initializes database connection, IAM, History manager, and ML model on startup,
    and closes database connection on shutdown.
    '''
    # Specifying the global variables used during the application
    global db_connection, iam_instance, history_manager_instance, model_instance
 
    # Print out of when the application started up
    print(f"[{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Application starting up...")
   
    try:
        # Step 1:  Load Environment Variables (best placed here for lifecycle)
        project_root = Path(__file__).resolve().parent
        dotenv_path = project_root / 'credentials.env'
        load_dotenv(dotenv_path=dotenv_path)
 
        # Step 1a: Retrieving variables from
        db_password                 = os.getenv('DB_PASSWORD')
        db_string_template          = os.getenv('DB_STRING')
        db_name                     = os.getenv('DB_NAME', 'Hate_App')
        predictions_collection_name = os.getenv('PREDICTIONS_COLLECTION', 'predictions')
 
        # Step 1b: Addressing database password
        #        : - It is not possible to run application without the password
        if not db_password or not db_string_template:
            raise ValueError("Database credentials (DB_PASSWORD, DB_STRING) not found in .env file.")
 
        # Step 1c: Putting the passowrd in place
        db_connection_string = db_string_template.replace('<db_password>', db_password)
 
        # Step 2 : connecting to the database
        db_connection = Database(connection_string = db_connection_string, db_name = db_name)
        if db_connection.get_database() is None:
            raise RuntimeError("Database connection failed during startup.")
        print(f"[{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Database connection established.")
 
        # Step 3 : Initialising the IAM module
        iam_instance = IAM(db = db_connection)
        print(f"[{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] IAM manager initialized.")
 
        # Step 4 : Initialize History Manager instance
        history_manager_instance = History(db_connection=db_connection, collection_name=predictions_collection_name)
        print(f"[{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] History manager initialized.")
 
        # 5. Initialize Machine Learning Model
        model_path     = 'models_state/LR_English_TFIDF_TM_20250629.joblib'
        model_instance = SklearnModel(name='Logistic Regression')
        model_instance.load(model_path=model_path)
        print(f"[{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] ML Model '{model_instance.name}' loaded from {model_path}.")
 
        #############################################
        #        Inject dependencies                #
        #############################################
 
        # 1. Inject History Manager into its router
        set_history_manager(history_manager_instance)
       
        # 2. Inject IAM instance using FastAPI's dependency override mechanism
        # This tells FastAPI: whenever 'get_iam' dependency is requested,
        # instead of its default, provide our globally initialized 'iam_instance'.
        # This must be done on the main app object.
        # This lambda function captures 'iam_instance' *after* it's been initialized.
        app.dependency_overrides[get_iam] = lambda: iam_instance
       
        print(f"[{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Dependencies injected into API routers.")
 
    # ... except when things go wrong
    except Exception as e:
        print(f"[{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] CRITICAL: Application startup failed: {e}")
        raise RuntimeError(f"Failed to initialize essential services: {e}") from e
 
    # Yield control to start allowing requests to be served
    yield
 
    # --- Shutdown Logic ---
    print(f"[{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Application shutting down...")
    if db_connection:
        db_connection.close_connection()
        print(f"[{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Database connection closed during shutdown.")
 
 
# --- FastAPI Application Instance ---
app = FastAPI(
    title        = 'Hate Speech Detection for Education',
    description  = 'API module for the app',
    version      = '1.0.0',
    lifespan     = lifespan # Use the lifespan context manager for startup/shutdown
)
 
# --- CORS Configuration ---
origins = [
    "http://localhost:5173",
    "http://your-production-react-app.com",
]
 
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
 
# --- Include API Routers ---
app.include_router(iam_router, tags=['IAM Authentication'])
app.include_router(history_router, tags=['Predictions History'])
 
# --- Define Pydantic Model for Prediction Request ---
class PredictionRequest(BaseModel):
    text: str = Field(..., example="This is a test sentence.")
 
# --- General Prediction Endpoint ---
@app.post('/predict',
          summary="Predict hate speech",
          description="Analyzes input text to predict if it contains hate speech.",
          response_description="Returns the input text and the model's prediction (0 or 1).")
async def predict_hate_speech(
    request: PredictionRequest,
    current_user: User = Depends(get_current_user) # This correctly uses get_current_user from utils.api
):
    '''
    Performs hate speech prediction on the given text. Requires authentication.
 
    - **text**: The input text to classify.
    '''
    if model_instance is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="ML model not loaded. Service unavailable."
        )
 
    try:
        prediction_result = model_instance.predict(request.text)
        return {"text": request.text, "prediction": int(prediction_result)}
    except Exception as e:
        print(f"An error occurred during prediction: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An error occurred during prediction processing."
        )
 

# Importing prediction logging functionality
from backend.utils.prediction_logger import PredictionLogger

# Pydantic model for the prediction input
class PredictionInput(BaseModel):
    '''
    It represents the input structure for predictions.
    Used by the frontend to send data.
    '''
    text   : str                    # The text to classify
    reason : Optional[str] = None  # Optional justification or reason
    human_label  : Optional[str] = None

# Pydantic model for the prediction response
class PredictionOutput(BaseModel):
    '''
    It represents the structure of the prediction response.
    Sent back to the frontend after processing.
    '''
    prediction : str               # The final predicted label
    message    : str               # Status or info message

@app.post('/predict', response_model = PredictionOutput)
async def predict_text(input: PredictionInput, username: str = "anonymous"): #,current_user: User = Depends(iam.get_user) (if oauth is completed we can use this to verify user)
    '''
    Accepts a text input and predicts whether it is hate or not.
    Also logs the prediction into the MongoDB collection.

    Input args:
    - input (PredictionInput) : Contains user input text and optional reason
    '''
    try:
        # Step 1 - Extract the text ,optional reason and optional human label
        input_text = input.text
        reason     = input.reason
        human_label  = input.human_label

        # Step 2 - Run prediction using the existing ML model
        pred_class = model.predict_batch([input_text])[0]
        label      = 'hate' if pred_class == 1 else 'not hate'

        # Step 3 - Log the prediction into the MongoDB collection
        logger = PredictionLogger()
        logger.log_prediction(input_text = input_text, label = label, reason = reason, human_label=human_label, username = username)

        # Step 4 - Return the prediction result to the user
        return PredictionOutput(prediction = label, message = 'Prediction completed successfully.')

    # Handling error if any step fails
    except Exception as e:
        raise HTTPException(
            status_code = status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail      = f"Prediction failed due to error: {str(e)}",
        )
