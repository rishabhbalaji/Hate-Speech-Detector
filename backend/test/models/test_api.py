import unittest
from unittest.mock import MagicMock
from fastapi import HTTPException, status

# Importing endpoints
from models.api import (

    # HuggingFace related imports
    set_hf_generative_model,
    get_hf_generative_model,
    predict_hf_generative,
    HFGenerativeRequest,

    # Sklearn related imports
    set_sklearn_model,
    get_sklearn_model,
    predict_sklearn,
    SklearnRequest
)

############################################################
#       Tests for Model 1 - HuggingFaceGenerative          #
############################################################

class TestHuggingFaceAPI(unittest.IsolatedAsyncioTestCase):
    '''
    Test suite for the HuggingFaceGenerative model API endpoints.
    '''

    def tearDown(self):
        '''
        Ensures the global model instance is reset after each test
        to maintain test isolation.
        '''
        # Reset the model to None
        set_hf_generative_model(None)

    def test_get_hf_model_not_loaded(self):
        '''
        Tests that get_hf_generative_model raises a 503 HTTPException
        if the model has not been set.
        '''
        # Using assertRaises to check for the expected exception
        with self.assertRaises(HTTPException) as ctx:
            get_hf_generative_model()
        
        # Verify the status code of the raised exception
        self.assertEqual(ctx.exception.status_code, status.HTTP_503_SERVICE_UNAVAILABLE)
        # Verify the detail message
        self.assertEqual(ctx.exception.detail, 'HuggingFace Generative model is not loaded.')

    def test_set_and_get_hf_model(self):
        '''
        Tests that a model can be set and then retrieved successfully.
        '''
        # Create a mock model object
        mock_model = MagicMock()
        
        # Set the mock model as the global instance
        set_hf_generative_model(mock_model)
        
        # Retrieve the model
        retrieved_model = get_hf_generative_model()
        
        # Assert that the retrieved model is the same as the one we set
        self.assertIs(retrieved_model, mock_model)

    async def test_predict_hf_generative_success_hate_speech(self):
        '''
        Tests a successful prediction indicating hate speech.
        '''
        # Create a mock model
        mock_model = MagicMock()
        # Configure the mock model's methods to return test values
        mock_model.predict.return_value      = 0.95
        mock_model.predict_text.return_value = 'Contextual Explanation: This text is offensive.'
        
        # Set the global model instance
        set_hf_generative_model(mock_model)
        
        # Create a request object
        request = HFGenerativeRequest(text='some hateful text')
        
        # Call the prediction endpoint
        response = await predict_hf_generative(request=request, model=get_hf_generative_model())

        # Assert the response values are correct
        self.assertTrue(response.is_hate_speech)
        self.assertEqual(response.hate_speech_probability, 0.95)
        self.assertEqual(response.explanation, 'This text is offensive.')
        self.assertEqual(response.input_text, 'some hateful text')

    async def test_predict_hf_generative_success_no_hate_speech(self):
        '''
        Tests a successful prediction indicating no hate speech.
        '''
        # Create and configure a mock model for a non-hate speech case
        mock_model = MagicMock()
        mock_model.predict.return_value = 0.10
        mock_model.predict_text.return_value = 'Contextual Explanation: This text is benign.'
        set_hf_generative_model(mock_model)
        
        # Create a request
        request = HFGenerativeRequest(text='some normal text')
        
        # Get the prediction
        response = await predict_hf_generative(request=request, model=get_hf_generative_model())

        # Assert the response is correct
        self.assertFalse(response.is_hate_speech)
        self.assertEqual(response.hate_speech_probability, 0.10)
        self.assertEqual(response.explanation, 'This text is benign.')

    async def test_predict_hf_generative_no_explanation(self):
        '''
        Tests the case where the model output does not contain the explanation key.
        '''
        # Create a mock model that returns text without the explanation trigger
        mock_model = MagicMock()
        mock_model.predict.return_value = 0.8
        mock_model.predict_text.return_value = 'Some other model output.'
        set_hf_generative_model(mock_model)
        
        # Create a request
        request = HFGenerativeRequest(text='test text')
        
        # Get the prediction
        response = await predict_hf_generative(request=request, model=get_hf_generative_model())
        
        # Assert the fallback explanation is used
        self.assertEqual(response.explanation, 'Explanation not available.')

    async def test_predict_hf_generative_internal_error(self):
        '''
        Tests that a 500 HTTPException is raised if the model's predict method fails.
        '''
        # Create a mock model configured to raise an error
        mock_model = MagicMock()
        mock_model.predict.side_effect = Exception('Model prediction failed')
        set_hf_generative_model(mock_model)
        
        # Create a request
        request = HFGenerativeRequest(text='some text')
        
        # Assert that the correct exception and status code are raised
        with self.assertRaises(HTTPException) as ctx:
            await predict_hf_generative(request=request, model=get_hf_generative_model())
        
        self.assertEqual(ctx.exception.status_code, status.HTTP_500_INTERNAL_SERVER_ERROR)

############################################################
#           Tests for Model 2 - SklearnModel               #
############################################################

class TestSklearnAPI(unittest.IsolatedAsyncioTestCase):
    '''
    Test suite for the SklearnModel model API endpoints.
    '''

    def tearDown(self):
        '''
        Ensures the global model instance is reset after each test.
        '''
        # Reset the model
        set_sklearn_model(None)

    def test_get_sklearn_model_not_loaded(self):
        '''
        Tests that get_sklearn_model raises a 503 HTTPException
        if the model has not been set.
        '''
        # Check for the expected exception when the model is not loaded
        with self.assertRaises(HTTPException) as ctx:
            get_sklearn_model()
        
        # Verify status code and detail message
        self.assertEqual(ctx.exception.status_code, status.HTTP_503_SERVICE_UNAVAILABLE)

    def test_set_and_get_sklearn_model(self):
        '''
        Tests that a model can be set and then retrieved successfully.
        '''
        # Create a mock model object
        mock_model = MagicMock()
        
        # Set the mock model
        set_sklearn_model(mock_model)
        
        # Retrieve the model
        retrieved_model = get_sklearn_model()
        
        # Assert the correct model was retrieved
        self.assertIs(retrieved_model, mock_model)

    async def test_predict_sklearn_success_hate_speech(self):
        '''
        Tests a successful prediction indicating hate speech.
        '''
        # Create and configure the mock model
        mock_model                          = MagicMock()
        mock_model.predict.return_value      = 0.88
        mock_model.predict_text.return_value = 'The model predicts HATE SPEECH with a confidence of 88.00%.'
        set_sklearn_model(mock_model)

        # Create a request
        request = SklearnRequest(text='some bad words')

        # Get the prediction
        response = await predict_sklearn(request = request, model = get_sklearn_model())
        
        # Assert the response is correct
        self.assertTrue(response.is_hate_speech)
        self.assertEqual(response.hate_speech_probability, 0.88)
        self.assertIn('HATE SPEECH', response.explanation)
        self.assertEqual(response.input_text, 'some bad words')

    async def test_predict_sklearn_internal_error(self):
        '''
        Tests that a 500 HTTPException is raised if the model's predict method fails.
        '''
        # Create a mock model configured to raise an error
        mock_model = MagicMock()
        mock_model.predict.side_effect = ValueError('Prediction failed')
        set_sklearn_model(mock_model)
        
        # Create a request
        request = SklearnRequest(text = 'some text')

        # Assert that the correct exception is raised
        with self.assertRaises(HTTPException) as ctx:
            await predict_sklearn(request = request, model = get_sklearn_model())

        # Check the status code and that the original error is in the detail message
        self.assertEqual(ctx.exception.status_code, status.HTTP_500_INTERNAL_SERVER_ERROR)
        self.assertIn('Prediction failed', ctx.exception.detail)


# This allows running the tests from the command line
if __name__ == '__main__':
    unittest.main()