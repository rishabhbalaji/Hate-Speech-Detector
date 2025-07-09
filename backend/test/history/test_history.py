import unittest
import datetime
from unittest.mock import MagicMock, patch
from history.predictions import Predictions
from utils.database import Database
from history.history import History

class TestHistory(unittest.TestCase):
    '''
    Unit tests for the History class.
    '''

    def setUp(self):
        '''
        Set up for tests. We'll mock the Database class to control its behavior.
        '''
        # Create a mock Database object
        self.mock_db         = MagicMock(spec=Database)
        self.collection_name = 'test_predictions_history'
        self.history_instance = History(db_connection = self.mock_db, collection_name = self.collection_name)

        # Sample raw database records for mocking get_records
        self.raw_record1 = {
            '_id'        : 'rec1',
            'username'   : 'userA',
            'text'       : 'Hello world.',
            'timestamp'  : datetime.datetime(2024, 7, 1, 10, 0, 0),
            'human_label': True,
            'ai_label'   : True,
            'reason'     : 'Initial test'
        }
        self.raw_record2 = {
            '_id'        : 'rec2',
            'username'   : 'userB',
            'text'       : 'Another text example.',
            'timestamp'  : datetime.datetime(2024, 7, 5, 12, 30, 0),
            'human_label': False,
            'ai_label'   : True
        }
        self.raw_record3 = {
            '_id'        : 'rec3',
            'username'   : 'userA',
            'text'       : 'Third text.',
            'timestamp'  : datetime.datetime(2024, 7, 3, 0, 0, 0),
            'human_label': True,
            'ai_label'   : False
        }
        self.raw_record4 = {
            '_id'        : 'rec4',
            'username'   : 'userC',
            'text'       : 'Most recent text.',
            'timestamp'  : datetime.datetime(2024, 7, 8, 9, 0, 0), # Most recent
            'human_label': False,
            'ai_label'   : False
        }

    def test_history_initialization_valid(self):
        '''
        Test that History initializes correctly with valid inputs.
        '''
        # Check - Are all the objects of the expected time?
        self.assertIsInstance(self.history_instance, History)
        self.assertEqual(self.history_instance._db, self.mock_db)
        self.assertEqual(self.history_instance._collection_name, 'test_predictions_history')

    def test_history_initialization_invalid_db_connection_type(self):
        '''
        Test initialization with a non-Database object for db_connection.
        '''
        # Check - Passing a string in-lieu of a database object?
        with self.assertRaisesRegex(TypeError, 'db_connection must be an instance of the Database class.'):
            History(db_connection = 'not_a_db_object', collection_name = 'some_collection')

    def test_history_initialization_invalid_collection_name_empty(self):
        '''
        Test initialization with an empty collection name.
        '''
        # Check - Passing an empty string in lieu of a full question name?
        with self.assertRaisesRegex(ValueError, 'collection_name must be a non-empty string.'):
            History(db_connection = self.mock_db, collection_name = '')

    def test_history_initialization_invalid_collection_name_whitespace(self):
        '''
        Test initialization with a whitespace-only collection name.
        '''
        # Check - Passing an empty string in effect (i.e a string with length but no characters) for collection?
        with self.assertRaisesRegex(ValueError, 'collection_name must be a non-empty string.'):
            History(db_connection=self.mock_db, collection_name='   ')

    def test_retrieve_predictions_all_records(self):
        '''
        Test retrieving all predictions without username filter or limit.
        '''
        # Specifying what we want returned from our database
        self.mock_db.get_records.return_value = [
            self.raw_record4, # Jul 8
            self.raw_record2, # Jul 5
            self.raw_record3, # Jul 3
            self.raw_record1  # Jul 1
        ]
        # Retrieving our predictions
        predictions_collection = self.history_instance.retrieve_predictions()

        # Check - Has an object type predictions be returned? 
        self.assertIsInstance(predictions_collection, Predictions)

        # Check - Has the length of predictions actually turned out as 4?
        self.assertEqual(len(predictions_collection), 4)

        # Verify get_records was called correctly
        self.mock_db.get_records.assert_called_once_with(
            collection_name = self.collection_name,
            query           = {},
            limit           = 0,
            sort            = {'timestamp': -1}
        )
        # Check - Are the predictions in the expected order?
        self.assertEqual(predictions_collection[0].get_datetime_object(), self.raw_record4['timestamp'])
        self.assertEqual(predictions_collection[1].get_datetime_object(), self.raw_record2['timestamp'])
        self.assertEqual(predictions_collection[2].get_datetime_object(), self.raw_record3['timestamp'])
        self.assertEqual(predictions_collection[3].get_datetime_object(), self.raw_record1['timestamp'])

    def test_retrieve_predictions_with_username_filter(self):
        '''
        Test retrieving predictions filtered by username.
        '''
        # Check - Specifying the records for ueser A in order
        self.mock_db.get_records.return_value = [
            self.raw_record3, # Jul 3 (more recent for userA)
            self.raw_record1  # Jul 1 (less recent for userA)
        ]
        # Specifying we want 
        predictions_collection = self.history_instance.retrieve_predictions(username='userA')

        # Check - Is a predictions object returned?
        self.assertIsInstance(predictions_collection, Predictions)

        # Check - Are the two records returned?
        self.assertEqual(len(predictions_collection), 2)
        self.assertEqual(predictions_collection[0]._username, 'userA')
        self.assertEqual(predictions_collection[1]._username, 'userA')

        # Check - Is the time scamp correct?
        self.assertEqual(predictions_collection[0].get_datetime_object(), self.raw_record3['timestamp']) 
        self.assertEqual(predictions_collection[1].get_datetime_object(), self.raw_record1['timestamp'])


        # Check - Was the database called with correct number of calls (once)
        self.mock_db.get_records.assert_called_once_with(
            collection_name = self.collection_name,
            query           = {'username': 'userA'},
            limit           = 0,
            sort            = {'timestamp': -1}
        )

    def test_retrieve_predictions_with_limit(self):
        '''
        Test retrieving a limited number of predictions.
        '''
        # Specifying the return of database
        self.mock_db.get_records.return_value = [
            self.raw_record4, # Most recent overall
            self.raw_record2  # Second most recent overall
        ]
        # Retrieving the records from mock databse
        predictions_collection = self.history_instance.retrieve_predictions(limit=2)

        # Check - Has a predictions been returned?
        self.assertIsInstance(predictions_collection, Predictions)

        # Check - Has two records been returne
        self.assertEqual(len(predictions_collection), 2)

        # Check - Have the time stamps been returned correct?
        self.assertEqual(predictions_collection[0].get_datetime_object(), self.raw_record4['timestamp'])
        self.assertEqual(predictions_collection[1].get_datetime_object(), self.raw_record2['timestamp'])

        # Check - Was the database called correctly?
        self.mock_db.get_records.assert_called_once_with(
            collection_name = self.collection_name,
            query           = {},
            limit           = 2,
            sort            = {'timestamp': -1}
        )

    def test_retrieve_predictions_no_records_found(self):
        '''
        Test retrieving predictions when the database returns an empty list.
        '''
        # Speicfying a return of no return
        self.mock_db.get_records.return_value = []

        # Retrieving our empty records
        predictions_collection = self.history_instance.retrieve_predictions()

        # Check - Was a predictions object returned (regardless of no result)?
        self.assertIsInstance(predictions_collection, Predictions)

        # Check - Were zero records returned?
        self.assertEqual(len(predictions_collection), 0)

        # Check - Was database called once with no arguments?
        self.mock_db.get_records.assert_called_once() 

    def test_retrieve_predictions_database_error(self):
        '''
        Test retrieving predictions when database.get_records encounters an error.
        '''
        # Simulate a database error by making get_records return an empty list
        self.mock_db.get_records.return_value = []

        # Use patch to capture print statements from History class if it prints errors
        with patch('builtins.print') as mock_print: 
            predictions_collection = self.history_instance.retrieve_predictions()
            
            # Check - Predictions still returned?
            self.assertIsInstance(predictions_collection, Predictions)

            # Check - no records returned?
            self.assertEqual(len(predictions_collection), 0)
            mock_print.assert_not_called() 

    def test_retrieve_predictions_malformed_record(self):
        '''
        Test that malformed records (missing essential keys, wrong types) are skipped.
        '''
        # Malformed record - missing certain attributes
        malformed_record = {
            '_id'     : 'malformed',
            'username': 'userX',
            'text'    : 'Bad data record.'
        }
        # Adding malformed record inside other records
        self.mock_db.get_records.return_value = [
            self.raw_record2, # Jul 5 (valid)
            malformed_record,
            self.raw_record1  # Jul 1 (valid)
        ]
        # Use patch to capture print statements for verification
        with patch('builtins.print') as mock_print:
            predictions_collection = self.history_instance.retrieve_predictions()

            # Check - Predictions returned
            self.assertIsInstance(predictions_collection, Predictions)

            # Check - Only valid records (2) returned
            self.assertEqual(len(predictions_collection), 2) 

            # Check that the valid records are present and in correct order
            self.assertEqual(predictions_collection[0].get_datetime_object(), self.raw_record2['timestamp'])
            self.assertEqual(predictions_collection[1].get_datetime_object(), self.raw_record1['timestamp'])

            # Assert that a message indicating the malformed record was printed
            mock_print.assert_any_call(
                unittest.mock.ANY # Use unittest.mock.ANY for the first argument to print
            )
            # More specific assertion for the print message (if needed)
            # Find the call that contains "Skipping malformed record"
            found_msg = False
            for call in mock_print.call_args_list:
                if 'Skipping malformed record' in call.args[0]:
                    found_msg = True
                    self.assertRegex(call.args[0], r'Skipping malformed record \(ID: malformed\): .*')
                    break
            self.assertTrue(found_msg, "Expected 'Skipping malformed record' message not found.")


    def test_retrieve_predictions_invalid_username_input(self):
        '''
        Test that retrieve_predictions raises ValueError for invalid username types.
        '''
        # Check - Trying to recevied records with no username
        with self.assertRaisesRegex(ValueError, 'Username must be a non-empty string if provided.'):
            self.history_instance.retrieve_predictions(username='')
        
        # Check - database query not called (as username invalid)
        self.mock_db.get_records.assert_not_called() 
        self.mock_db.get_records.reset_mock() 

        # Test whitespace string
        with self.assertRaisesRegex(ValueError, 'Username must be a non-empty string if provided.'):
            self.history_instance.retrieve_predictions(username='   ')
        self.mock_db.get_records.assert_not_called()
        self.mock_db.get_records.reset_mock()

        # Test non-string type (e.g., int)
        with self.assertRaisesRegex(ValueError, 'Username must be a non-empty string if provided.'):
            self.history_instance.retrieve_predictions(username=123)
        self.mock_db.get_records.assert_not_called()
        self.mock_db.get_records.reset_mock()


if __name__ == '__main__':
    unittest.main(argv = ['first-arg-is-ignored'], exit = False)