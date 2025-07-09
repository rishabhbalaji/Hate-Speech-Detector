import unittest
import datetime
from history.prediction import Prediction 

class TestPrediction(unittest.TestCase):
    '''
    Test cases for the Prediction class to ensure its robustness
    and correct behavior under various inputs, including valid
    data and invalid data that should raise specific errors.
    '''

    def test_successful_initialization(self):
        '''
        Verifies that a Prediction object can be successfully created
        when provided with all valid and correctly formatted inputs.
        It checks if the object is instantiated and if its internal
        attributes are set correctly.
        '''
        # Properties of correct prediction
        username     = 'test_user'
        datetime_str = '12th June 2025'           # Check that th can be handled
        text         = 'This is a test comment.'
        human        = True
        ai           = False

        # Setting up the prediction object
        prediction = Prediction(username, datetime_str, text, human, ai)


        # Check that objects are correctly set
        self.assertIsInstance(prediction, Prediction)
        self.assertEqual(prediction._username, username)
        self.assertIsInstance(prediction._datetime, datetime.datetime)
        self.assertEqual(prediction._datetime.year, 2025)
        self.assertEqual(prediction._datetime.month, 6) # June is month 6
        self.assertEqual(prediction._datetime.day, 12)
        
        # Check default time components when none provided
        self.assertEqual(prediction._datetime.hour, 0)
        self.assertEqual(prediction._datetime.minute, 0)
        self.assertEqual(prediction._datetime.second, 0)
        self.assertEqual(prediction._text, text)
        self.assertEqual(prediction._human, human)
        self.assertEqual(prediction._ai, ai)
        self.assertEqual(prediction._score, 0) # human=True, ai=False, so score=0

    def test_get_method_output(self):
        '''
        Tests that the `get()` method correctly retrieves and returns
        the prediction's attributes as a dictionary. It verifies both
        the structure and the values of the returned dictionary.
        '''
        # Properties of prediction 2
        username     = 'another_user'
        datetime_str = '1st January 2024 10:30:00' # Keep the 'st' as dateutil handles it. Add a time component for more complete ISO test.
        text         = 'Another piece of text.'
        human        = False
        ai           = True

        # Creating prediction 2
        prediction = Prediction(username, datetime_str, text, human, ai)

        # Creating the exact same data
        expected_datetime_obj = datetime.datetime(2024, 1, 1, 10, 30, 0)
        expected_datetime_iso = expected_datetime_obj.isoformat()

        # Expected output
        expected_output = {
            'username': 'another_user',
            'datetime': expected_datetime_iso, 
            'text'    : 'Another piece of text.',
            'human'   : False,
            'ai'      : True,
            'score'   : 0 
        }
        # Check - Is output predicted?
        self.assertEqual(prediction.get(), expected_output)

    def test_init_raises_value_error_for_empty_username(self):
        '''
        Ensures that a `ValueError` is raised if the username
        provided during initialization is an empty string.
        '''
        with self.assertRaisesRegex(ValueError, 'Username must be a non-empty string.'):

            # Set prediction for no username
            Prediction('', '12th June 2025', 'text', True, False)

    def test_init_raises_value_error_for_whitespace_username(self):
        '''
        Ensures that a `ValueError` is raised if the username
        provided during initialization consists only of whitespace.
        '''
        with self.assertRaisesRegex(ValueError, 'Username must be a non-empty string.'):

            # Set username with length but no actual characters
            Prediction('   ', '12th June 2025', 'text', True, False)

    def test_init_raises_value_error_for_invalid_datetime_format(self):
        '''
        Verifies that a `ValueError` is raised if the datetime string
        is not a valid, recognizable date/time string by dateutil.parser.
        '''
        # Check - Is exception raised when we have a string, no a datetime?
        with self.assertRaisesRegex(ValueError, 'Datetime must be a valid, recognizable date/time string.'):
            Prediction('user', 'not a date time', 'text', True, False)

        # Check - An alternative invalid string data format
        with self.assertRaisesRegex(ValueError, 'Datetime must be a valid, recognizable date/time string.'):
            Prediction('user', 'XYZ', 'text', True, False)

        # Check - A string that is a date format but not a real date.
        with self.assertRaisesRegex(ValueError, 'Datetime must be a valid, recognizable date/time string.'):
            Prediction('user', '30th February 2024', 'text', True, False)


    def test_init_raises_value_error_for_empty_text(self):
        '''
        Checks that a `ValueError` is raised if the text content
        provided during initialization is an empty string.
        '''
        with self.assertRaisesRegex(ValueError, 'Text must be a non-empty string.'):
            
            # Passing a null string (i.e. no length)
            Prediction('user', '12th June 2025', '', True, False)

    def test_init_raises_value_error_for_whitespace_text(self):
        '''
        Checks that a `ValueError` is raised if the text content
        provided during initialization consists only of whitespace.
        '''
        with self.assertRaisesRegex(ValueError, 'Text must be a non-empty string.'):
            
            # Passing a text but with no string.
            Prediction('user', '12th June 2025', '   ', True, False)


    def test_init_raises_type_error_for_non_string_username(self):
        '''
        Confirms that a `ValueError` (due to the type check failing
        before string methods are called) is raised if the username
        is not a string.
        '''
        # Still ValueError as the isinstance check for str happens before strip()
        with self.assertRaisesRegex(ValueError, 'Username must be a non-empty string.'):
            Prediction(123, '12th June 2025', 'text', True, False)

    def test_init_raises_type_error_for_non_string_text(self):
        '''
        Confirms that a `ValueError` (due to the type check failing
        before string methods are called) is raised if the text
        content is not a string.
        '''
        with self.assertRaisesRegex(ValueError, 'Text must be a non-empty string.'):
            
            # Passing integer instead of string for a text
            Prediction('user', '12th June 2025', 123, True, False)

    def test_init_raises_type_error_for_non_boolean_human(self):
        '''
        Ensures that a `TypeError` is raised if the `human` prediction
        is not a boolean value.
        '''
        # Passing a boolean value but stored as a string
        with self.assertRaisesRegex(TypeError, 'Human prediction must be a boolean.'):
            Prediction('user', '12th June 2025', 'text', 'True', False)
        
        # Passing an integer in-lieu of a boolean (Sometimes 1 can be true)
        with self.assertRaisesRegex(TypeError, 'Human prediction must be a boolean.'):
            Prediction('user', '12th June 2025', 'text', 1, False)

    def test_init_raises_type_error_for_non_boolean_ai(self):
        '''
        Ensures that a `TypeError` is raised if the `ai` prediction
        is not a boolean value.
        '''
        # Passing AI a boolean (but stored as a string)
        with self.assertRaisesRegex(TypeError, 'AI prediction must be a boolean.'):
            Prediction('user', '12th June 2025', 'text', True, 'False')

        # Passing a AI boolean (Sometimes 0 can be a False but that is not how it should work)
        with self.assertRaisesRegex(TypeError, 'AI prediction must be a boolean.'):
            Prediction('user', '12th June 2025', 'text', True, 0)

# This block allows you to run tests directly from the script
if __name__ == '__main__':
    unittest.main(argv=['first-arg-is-ignored'], exit=False)