import unittest
import datetime
import json
from unittest.mock import MagicMock, patch
from fastapi import HTTPException, status
from fastapi.testclient import TestClient
from history.api import router, set_history_manager
from history.history import History
from history.predictions import Predictions
from history.prediction import Prediction
from utils.database import Database
import sys
import os
from fastapi import FastAPI

# Retrieving the path
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.abspath(os.path.join(current_dir, '..', '..'))

# Updating the system path for testing
sys.path.insert(0, project_root)
sys.path.insert(0, os.path.join(project_root, 'history'))
sys.path.insert(0, os.path.join(project_root, 'utils'))

# Creating the FastAPI for input
test_app = FastAPI()
test_app.include_router(router)


class TestAPI(unittest.TestCase):
    '''
    Unit tests for the history/api.py FastAPI router.
    '''

    def setUp(self):
        '''
        Set up for each test case.
        Mocks the History manager and sets it in the API router.
        '''
        # Mocking the history object
        self.mock_history_manager = MagicMock(spec = History)
        
        # Inject the mock history manager into the router
        set_history_manager(self.mock_history_manager)

        # Create a TestClient for the FastAPI app
        self.client = TestClient(test_app)

        # Sample Prediction objects (these are actual Prediction instances)
        self.pred1 = Prediction("user1", "2024-07-01 10:00:00", "Text A", True, True)
        self.pred2 = Prediction("user2", "2024-07-05 11:00:00", "Text B", False, True)
        self.pred3 = Prediction("user1", "2024-07-03 12:00:00", "Text C", True, False)
        self.pred4 = Prediction("user3", "2024-07-08 13:00:00", "Text D", False, False)

    def tearDown(self):
        '''
        Clean up after each test case.
        Reset the history manager to None to avoid side effects between tests.
        '''
        # Reset the history manager at close down
        set_history_manager(None) 

    def test_get_predictions_success_all(self):
        '''
        Test retrieving all predictions successfully.
        '''
        # What will be returned from DB query
        mock_predictions_collection = Predictions(initial_predictions=[
            self.pred4, self.pred2, self.pred3, self.pred1
        ])

        # Specifying what the history manager will return
        self.mock_history_manager.retrieve_predictions.return_value = mock_predictions_collection

        # Retrieving the API response
        response = self.client.get('/predictions/') 

        # Check status code 200 - for valid repsponse
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        response_data = response.json()

        # Check - 4 records returned?
        self.assertEqual(len(response_data), 4)
        
        # Check - Were all the records retrieved correctly?
        self.assertEqual(response_data[0]['username'], self.pred4.get()['username'])
        self.assertEqual(response_data[0]['datetime'], self.pred4.get()['datetime'])
        self.assertEqual(response_data[1]['username'], self.pred2.get()['username'])
        self.assertEqual(response_data[1]['datetime'], self.pred2.get()['datetime'])

        # Check - Was the retrieve method only called once?
        self.mock_history_manager.retrieve_predictions.assert_called_once_with(
            username = None, limit = 0
        )

    def test_get_predictions_success_with_username(self):
        '''
        Test retrieving predictions filtered by username.
        '''
        # Specifying what is returned when username provided
        mock_predictions_collection = Predictions(initial_predictions=[
            self.pred3, self.pred1
        ])

        # Specifying the retrieval
        self.mock_history_manager.retrieve_predictions.return_value = mock_predictions_collection

        # Retrieving the response form API
        response = self.client.get('/predictions/?username=user1')

        # Check - Ok status (code 200?)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        response_data = response.json()

        # Check - 2 records returned?
        self.assertEqual(len(response_data), 2)

        # Check username and date of response?
        self.assertEqual(response_data[0]['username'], 'user1')
        self.assertEqual(response_data[0]['datetime'], self.pred3.get()['datetime'])

        # Check - Was query only called once?
        self.mock_history_manager.retrieve_predictions.assert_called_once_with(
            username = 'user1', limit = 0
        )

    def test_get_predictions_success_with_limit(self):
        '''
        Test retrieving a limited number of predictions.
        '''
        # Specifying return with the limit
        mock_predictions_collection = Predictions(initial_predictions=[
            self.pred4, self.pred2
        ])

        # Assigning return value
        self.mock_history_manager.retrieve_predictions.return_value = mock_predictions_collection

        # Calling the API
        response = self.client.get("/predictions/?limit=2")

        # Check - was error code correct?
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        response_data = response.json()

        # Check - 2 records returned?
        self.assertEqual(len(response_data), 2)

        # Check - Correct username?
        self.assertEqual(response_data[0]['username'], self.pred4.get()['username'])
        self.assertEqual(response_data[1]['username'], self.pred2.get()['username'])

        # Check - was query called with no username but limit of 2?
        self.mock_history_manager.retrieve_predictions.assert_called_once_with(
            username = None, limit = 2
        )

    def test_get_predictions_success_no_results(self):
        '''
        Test retrieving predictions when no records are found.
        '''
        # Specifying an empty return object
        self.mock_history_manager.retrieve_predictions.return_value = Predictions()

        # Querying database
        response = self.client.get('/predictions/?username=nonexistent')

        # Check - Status code 200 (even with no response)?
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # Check - No return (empty list)?
        self.assertEqual(response.json(), [])

        # Check - username and limit specified during single query?
        self.mock_history_manager.retrieve_predictions.assert_called_once_with(
            username = 'nonexistent', limit = 0
        )

    def test_get_predictions_invalid_limit_input(self):
        '''
        Test API behavior with invalid limit input (e.g., negative, too large).
        '''
        # Trying to get with an invalid limit
        response = self.client.get('/predictions/?limit=-5')

        # Check - Unprocessable entity (due to limit)
        self.assertEqual(response.status_code, status.HTTP_422_UNPROCESSABLE_ENTITY)
        self.assertIn("greater_than_equal", response.json()['detail'][0]['type'])

        # Check - Limit exceeding upper bounds
        response = self.client.get("/predictions/?limit=101")
        self.assertEqual(response.status_code, status.HTTP_422_UNPROCESSABLE_ENTITY)
        self.assertIn("less_than_equal", response.json()['detail'][0]['type'])

        # Check - alphabetical limit
        response = self.client.get("/predictions/?limit=abc")
        self.assertEqual(response.status_code, status.HTTP_422_UNPROCESSABLE_ENTITY)
        self.assertIn("int_parsing", response.json()['detail'][0]['type'])
        
        # Check - retrieval not called as error picked up earlier.
        self.mock_history_manager.retrieve_predictions.assert_not_called()

    def test_get_predictions_history_manager_not_initialized(self):
        '''
        Test retrieving predictions when the history manager has not been set (503 error).
        '''
        # Reset text manager (needed for this )
        set_history_manager(None) 

        # Calling the get method
        response = self.client.get('/predictions/')

        # Checking - error code and message
        self.assertEqual(response.status_code, status.HTTP_503_SERVICE_UNAVAILABLE)
        self.assertEqual(response.json()['detail'], 'History manager not initialized. Database connection might have failed.')
        
        # Check - Was the retrieval method not called?
        self.mock_history_manager.retrieve_predictions.assert_not_called()

    def test_get_predictions_history_manager_raises_value_error(self):
        '''
        Test API handling when history_manager.retrieve_predictions raises a ValueError.
        '''
        # Specifying a value error for username
        self.mock_history_manager.retrieve_predictions.side_effect = ValueError('Invalid username in history layer')

        # Getting response from API
        response = self.client.get('/predictions/?username=bad_user')

        # Check - Viewing status and error messages
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.json()['detail'], 'Invalid input: Invalid username in history layer')
        
        # Check retrieval only called once
        self.mock_history_manager.retrieve_predictions.assert_called_once_with(username = 'bad_user', limit = 0)

    def test_get_predictions_history_manager_raises_generic_exception(self):
        '''
        Test API handling when history_manager.retrieve_predictions raises a generic Exception.
        '''
        # Specifying an error when retrieval takes place
        self.mock_history_manager.retrieve_predictions.side_effect = Exception('Something went wrong internally')

        with patch('builtins.print') as mock_print:

            # calling the API
            response = self.client.get('/predictions/')

            # Check - Was internal error code returned?
            self.assertEqual(response.status_code, status.HTTP_500_INTERNAL_SERVER_ERROR)
            self.assertEqual(response.json()['detail'], 'An unexpected error occurred while processing your request.')
            
            # check - Retrieval only called once?
            self.mock_history_manager.retrieve_predictions.assert_called_once_with(username=None, limit=0)
            mock_print.assert_called_once()
            self.assertIn('An error occurred while fetching predictions', mock_print.call_args[0][0])


if __name__ == '__main__':
    unittest.main(argv = ['first-arg-is-ignored'], exit = False)