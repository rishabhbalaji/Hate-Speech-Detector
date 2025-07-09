import datetime
from fastapi import APIRouter, HTTPException, Query, status
from typing import Optional, List
from pydantic import BaseModel, Field
from history.prediction import Prediction
from history.predictions import Predictions
from history.history import History
from utils.database import Database

class PredictionResponseModel(BaseModel):
    '''
    Pydantic model for a single prediction record returned by the API.
    '''
    username : str = Field(..., example  = 'john_doe')
    datetime : str = Field(..., example  = '2024-07-08T15:00:00') 
    text     : str = Field(..., example  = 'This is some sample text.')
    human    : bool = Field(..., example = True)
    ai       : bool = Field(..., example = False)
    score    : int = Field(..., example  = 0 )

    class Config:
        '''
        Ensures that the date time is put
        in an ISO fomat for use by front-end
        '''
        json_encoders = {
            datetime.datetime: lambda dt: dt.isoformat()
        }
        populate_by_name = True

# API Router
router = APIRouter(
    prefix    = '/predictions',  
    tags      = ['Predictions'],   
    responses = {404: {'description': 'Not found'}},
)
# History manager
# - This is global and will be used by the main
#   file 
history_manager: Optional[History] = None


def set_history_manager(manager: History):
    '''
    Set the history manager. It handles
    the histry
    '''
    # Making the global manager a global variable
    global history_manager

    # Setting the manaer against the global variable
    history_manager = manager


# API router
@router.get(
    '/',
    response_model = List[PredictionResponseModel],
    summary        = 'Retrieve historical predictions',
    description    = 'Fetches a list of historical prediction records, optionally filtered by username and limited by count.'
)
async def get_predictions(

    # .... Specifying that username is not required
    #      This will allow us to get all the users
    username: Optional[str] = Query(
        None,
        min_length  = 1,
        max_length  = 50,
        description = 'Optional: Filter predictions by username.',
        example     = 'john_doe'
    ),
    # ... Specifying how many records we want to retrieve for
    #     our history. It is capped at 100 for practical reasons
    limit: int = Query(
        0,
        ge          = 0,
        le          = 100,
        description = 'Optional: Maximum number of predictions to retrieve (0 means no limit, max 100).',
    )
):
    '''
    Retrieves historical prediction records from the database.

    - username (str): Filter by a specific username.
    - limit    (int): Maximum number of records to return (0 for all).
    '''
    # Exception 1 - The history manager has not been set up
    #               This means unable retrieve records 
    if history_manager is None:
        raise HTTPException(
            status_code = status.HTTP_503_SERVICE_UNAVAILABLE,
            detail      = 'History manager not initialized. Database connection might have failed.'
        )

    # ... If we have a history, we can attempt to actually retrieve records
    try:

        # ... Passing limit and username
        predictions_collection: Predictions = history_manager.retrieve_predictions(
            username = username,
            limit    = limit
        )
        # Using the get method to convert our list to a dictionary for responding
        response_data = [
            PredictionResponseModel(**p.get()) for p in predictions_collection
        ]
        # Returning our data
        return response_data

    # Exception - Anything going wrong because of value passed
    except ValueError as e:
        raise HTTPException(
            status_code = status.HTTP_400_BAD_REQUEST,
            detail      = f"Invalid input: {e}"
        )
    
    # Unhandled eceptions
    except Exception as e:
        print(f"An error occurred while fetching predictions: {e}")
        raise HTTPException(
            status_code = status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail      = "An unexpected error occurred while processing your request."
        )