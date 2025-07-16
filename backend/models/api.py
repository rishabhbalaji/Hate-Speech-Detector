
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from typing import Optional
from models.hf_generative import HuggingFaceGenerative
from models.sklearn_model import SklearnModel

############################################################
#         Model 1 - HuggingFaceGenerative                  #
#             (hf_generative.py)                           #
############################################################

# Dependency injection set-up
_hf_model_instance: Optional[HuggingFaceGenerative] = None

def set_hf_generative_model(model: HuggingFaceGenerative):
    '''
    Sets the global Hugging Face model instance

    Input args:
    - model (HuggingFaceGenerative) : Model for use

    Return:
    - None
    '''
    # Bringing the HF model in scope
    global _hf_model_instance

    # Setting it to the 
    _hf_model_instance = model

def get_hf_generative_model() -> HuggingFaceGenerative:
    '''
    Dependency to get the loaded Hugging Face model instance.

    Input args:
    - None

    Return:
    - (HuggingFaceGenerative) - exception is not set
    '''
    # Check - Has the model been set?
    if _hf_model_instance is None:

        # ... If not, throwing 503 error
        raise HTTPException(
            status_code = status.HTTP_503_SERVICE_UNAVAILABLE,
            detail      = 'HuggingFace Generative model is not loaded.'
        )

    # Else, if model has been set, return it
    return _hf_model_instance


class HFGenerativeRequest(BaseModel):
    '''
    Request to be sent to our model
    '''
    # Specifying the 
    text: str = Field(..., min_length = 1, example = 'You are stupid and worthless.')

class HFGenerativeResponse(BaseModel):
    '''
    Response from the model
    '''
    # Parameters of the return
    is_hate_speech          : bool
    hate_speech_probability : float = Field(..., ge=0, le=1)
    explanation             : str
    input_text              : str

# API router
hf_generative_router = APIRouter()

# Prediction model
@hf_generative_router.post(
    '/predict',
    response_model = HFGenerativeResponse,
    summary        = 'Predict hate speech with explanation',
    description    = 'Analyzes text using the HuggingFace Generative model.'
)
async def predict_hf_generative(request: HFGenerativeRequest,
    model: HuggingFaceGenerative = Depends(get_hf_generative_model)) -> HFGenerativeResponse:
    '''
    Retrieves a hate speech detection classification

    Input args:
    - request (HFGenerativeRequest) : Request with test to be classifier
    - model (HuggingFaceGenerative) : Pre-trained HF generative model

    Return: 
    - HFGenerativeResponse
    '''
    # Performing the classification
    try:

        # ... Extracting test to be classifier
        input_text = request.text

        # ... Performing the classification
        hate_score            = model.predict(input_text)
        full_explanation_text = model.predict_text(input_text)

        # ... Identifying the explanation
        explanation_part = 'Explanation not available.'
        if 'Contextual Explanation:' in full_explanation_text:
            explanation_part = full_explanation_text.split("Contextual Explanation:", 1)[1].strip()


        # Formatting a response
        return HFGenerativeResponse(
            is_hate_speech          = (hate_score > 0.5),
            hate_speech_probability = hate_score,
            explanation             = explanation_part,
            input_text              = input_text
        )
    
    # Else, something has gone wrong
    except Exception as e:
        raise HTTPException(
            status_code = status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail      = f"An error occurred during prediction: {str(e)}"
        )
    

############################################################
#         Model 2 - HuggingFaceGenerative                  #
#             (sklearn_model.py)                           #
############################################################

# PyDantic representation of the model
_sklearn_model_instance: Optional[SklearnModel] = None

def set_sklearn_model(model: SklearnModel) -> None:
    '''
    Sets the global Sklearn model instance

    Input args:
    - model (SklearnModel) : TF+IDF / LR for progression

    Return:
    - None
    '''
    # Setting the model as global
    global _sklearn_model_instance

    # Setting 
    _sklearn_model_instance = model

def get_sklearn_model() -> SklearnModel:
    '''
    Dependency to get the loaded Sklearn model instance

    Input args:
    - None

    Return:
    - (SklearnModel) : Trained model for classification
    '''
    # Check - Has the model been set?
    if _sklearn_model_instance is None:

        # ... If not, raising a 503 error
        raise HTTPException(
            status.HTTP_503_SERVICE_UNAVAILABLE,
            'Sklearn model not loaded.'
        )
    
    # Else, if model set, returning the model
    return _sklearn_model_instance

# Pydantic models for the Sklearn model
class SklearnRequest(BaseModel):
    '''
    Representation of the request that is
    sent to the mode
    '''
    # Specifying the text to be classified
    text: str = Field(..., min_length = 1, example = 'This is a test sentence.')

class SklearnResponse(BaseModel):
    '''
    Response from the api model of the prediction
    that it makes
    '''
    # Parameters of the model
    is_hate_speech          : bool
    hate_speech_probability : float = Field(..., ge = 0, le = 1)
    explanation             : str
    input_text              : str

# Router for the Sklearn model
sklearn_router = APIRouter()

@sklearn_router.post('/predict', response_model = SklearnResponse,
                     summary = 'Predict with Sklearn (with basic explanation)')
async def predict_sklearn(request: SklearnRequest, 
                          model: SklearnModel = Depends(get_sklearn_model)) -> SklearnResponse:
    '''
    Retrieves a prediction about whather this is hate
    speech or not

    Input args:
    - request (SklearnRequest) : Request with text
    - model (SklearnModel)     : Trained model

    Return:
    - SklearnResponse
    '''
    try:
        # Get the probability from the model
        probability = model.predict(request.text)
        is_hate     = probability > 0.5
        
        # Generate the simple explanation text, mirroring the model's predict_text() method
        explanation_text = model.predict_text(text = request.text)
        
        # Constructing a
        return SklearnResponse(
            is_hate_speech          = is_hate,
            hate_speech_probability = probability,
            explanation             = explanation_text,
            input_text              = request.text
        )
    
    # Else, something has gone wrong
    except Exception as e:
        raise HTTPException(status.HTTP_500_INTERNAL_SERVER_ERROR, f"Prediction error: {e}")