import unittest
from unittest.mock import MagicMock, patch, call
from backend.utils.database import Database
from backend.quiz.question import Question
from backend.quiz.quiz import Quiz
from backend.quiz.game import Game
import numpy 


class TestGame(unittest.TestCase):
    '''
    Unit tests for the Game class.
    '''
    def setUp(self):
        '''
        Set up common mocks and objects before each test.
        '''
        # Mock the Database, Question, and Quiz classes
        self.mock_db                = MagicMock(spec = Database)
        self.mock_question_instance = MagicMock(spec = Question)
        self.mock_quiz_instance     = MagicMock(spec = Quiz)

        # Configure mock_db.get_records to return a list of question dictionaries
        self.sample_question_data = [
            {'question': 'What is 1+1?', 'A': '1', 'B': '2', 'C': '3', 'D': '4', 'answer': 1, 'level': 0},
            {'question': 'What is 2+2?', 'A': '3', 'B': '4', 'C': '5', 'D': '6', 'answer': 1, 'level': 0},
            {'question': 'What is 3+3?', 'A': '5', 'B': '6', 'C': '7', 'D': '8', 'answer': 1, 'level': 0},
            {'question': 'What is 4+4?', 'A': '7', 'B': '8', 'C': '9', 'D': '10', 'answer': 1, 'level': 0},
        ]
        self.mock_db.get_records.return_value = self.sample_question_data

        # Patch the actual Question and Quiz classes with our mocks for the scope of tests
        # These patches will be active for the duration of each test method that runs after setUp
        # Patch the class itself, so we can inspect how it was called
        self.patcher_question = patch('backend.quiz.game.Question') 
        self.MockQuestion     = self.patcher_question.start()
        # Configure the mock *class* to return our pre-defined mock instance when instantiated
        self.MockQuestion.return_value = self.mock_question_instance

        self.patcher_quiz     = patch('backend.quiz.game.Quiz')
        self.MockQuiz         = self.patcher_quiz.start()
        self.MockQuiz.return_value = self.mock_quiz_instance

        # Patch numpy.random.choice for deterministic question selection
        self.patcher_np_random_choice = patch('numpy.random.choice')
        self.mock_np_random_choice = self.patcher_np_random_choice.start()

    def tearDown(self):
        '''
        Clean up patches after each test.
        '''
        self.patcher_question.stop()
        self.patcher_quiz.stop()
        self.patcher_np_random_choice.stop()

    def test_init_valid_parameters_and_setup_success(self):
        '''
        Test that Game is initialized correctly and _setup is called with valid parameters.
        '''
        # Configure numpy.random.choice to return predictable indices for _setup
        # This will select the first two questions
        self.mock_np_random_choice.return_value = [0, 1] 

        # Initialize Game instance
        game = Game(db=self.mock_db, collection = 'test_collection', hardness = 0,
                    questions = 2, username = 'testuser')

        # Assertions for attributes
        self.assertEqual(game._db, self.mock_db)
        self.assertEqual(game._collection, 'test_collection')
        self.assertEqual(game._hardness, 0)
        self.assertEqual(game._questions, 2)
        self.assertEqual(game._username, 'testuser')
        self.assertEqual(game._col_write, 'quiz_scores')

        # Assertions for _setup method's side effects
        # Check if get_records was called correctly
        self.mock_db.get_records.assert_called_once_with(
            collection_name='test_collection',
            query={'level': 0}
        )

        # Check if Question objects were created based on selected indices
        expected_calls = [
            call(question=self.sample_question_data[0]['question'],
                 answers=[self.sample_question_data[0]['A'], self.sample_question_data[0]['B'],
                          self.sample_question_data[0]['C'], self.sample_question_data[0]['D']],
                 answer=self.sample_question_data[0]['answer']),
            call(question=self.sample_question_data[1]['question'],
                 answers=[self.sample_question_data[1]['A'], self.sample_question_data[1]['B'],
                          self.sample_question_data[1]['C'], self.sample_question_data[1]['D']],
                 answer=self.sample_question_data[1]['answer'])
        ]
        self.MockQuestion.assert_has_calls(expected_calls, any_order=False)
        self.assertEqual(self.MockQuestion.call_count, 2)

        # Check if Quiz was created with the mock Question instances
        self.MockQuiz.assert_called_once()

        # Verify the list passed to Quiz constructor contains our mock question instances
        # Access the arguments passed to the MockQuiz (the class mock)
        # call_args is a tuple: ( (positional_args), {keyword_args} )
        # [0] gets the positional arguments tuple, then [0] gets the first positional argument (which should be the list of questions)
        self.assertEqual(len(self.MockQuiz.call_args[1]['questions']), 2)
        self.assertIsInstance(self.MockQuiz.call_args[1]['questions'][0], MagicMock) # Check it received mock Question objects
        self.assertEqual(game._quiz, self.mock_quiz_instance)

    def test_init_valid_parameters_less_available_questions(self):
        '''
        Test that Game handles case where fewer questions are available than requested.
        '''
        # Only provide one question in DB response
        self.mock_db.get_records.return_value = [self.sample_question_data[0]]
        self.mock_np_random_choice.return_value = [0] 

        # Request 5 questions but only 1 is available
        game = Game(db=self.mock_db, collection='test_collection', hardness=0,
                    questions=5, username='testuser')

        self.assertEqual(game._questions, 5) 
        self.mock_db.get_records.assert_called_once()
        self.MockQuestion.assert_called_once() 
        self.MockQuiz.assert_called_once()
        
        # Access the arguments passed to the MockQuiz (the class mock)
        self.assertEqual(len(self.MockQuiz.call_args[1]['questions']), 1)

    def test_validate_db_raises_type_error_for_invalid_type(self):
        '''
        Test that _validate_db raises TypeError for non-Database instance.
        '''
        # Test 1 - Invalid database type?
        with self.assertRaisesRegex(TypeError, 'The db argument must be an instance of the Database class.'):
            Game(db='not_a_db', collection='c', hardness=0, questions=1, username='u')

    def test_validate_hardness_raises_type_error_for_non_integer(self):
        '''
        Test that _validate_hardness raises TypeError for non-integer hardness.
        '''
        # Test 1 - Incorrect hardness?
        with self.assertRaisesRegex(TypeError, 'The hardness argument must be an integer.'):
            Game(db = self.mock_db, collection = 'c', hardness = '0', questions = 1, username = 'u')

        # Test 2 - Hardness numeric but not integer?
        with self.assertRaisesRegex(TypeError, 'The hardness argument must be an integer.'):
            Game(db=self.mock_db, collection = 'c', hardness = 0.5, questions = 1, username = 'u')

    def test_validate_hardness_raises_value_error_for_invalid_value(self):
        '''
        Test that _validate_hardness raises ValueError for hardness outside [0, 1, 2].
        '''
        # Test 1 - Hardness too high
        with self.assertRaisesRegex(ValueError, 'The hardness argument must be 0, 1, or 2.'):
            Game(db = self.mock_db, collection = 'c', hardness = 3, questions = 1, username = 'u')

        # Test 2 - Hardess too low (<0)
        with self.assertRaisesRegex(ValueError, 'The hardness argument must be 0, 1, or 2.'):
            Game(db = self.mock_db, collection = 'c', hardness = -1, questions = 1, username = 'u')

    def test_validate_questions_raises_type_error_for_non_integer(self):
        '''
        Test that _validate_questions raises TypeError for non-integer questions.
        '''
        # Test 1 - Questions a string but of a number
        with self.assertRaisesRegex(TypeError, 'The questions argument must be an integer.'):
            Game(db=self.mock_db, collection = 'c', hardness = 0, questions = '1', username = 'u')
        
        # Test 2 - Floating point hardness
        with self.assertRaisesRegex(TypeError, 'The questions argument must be an integer.'):
            Game(db = self.mock_db, collection = 'c', hardness = 0, questions = 1.0, username = 'u')

    def test_validate_questions_raises_value_error_for_non_positive(self):
        '''
        Test that _validate_questions raises ValueError for non-positive questions.
        '''
        # Test 1 - 0 questions requested?
        with self.assertRaisesRegex(ValueError, 'The questions argument must be a positive integer.'):
            Game(db = self.mock_db, collection = 'c', hardness = 0, questions = 0, username = 'u')
        
        # Test 2 - Negative questions requested?
        with self.assertRaisesRegex(ValueError, 'The questions argument must be a positive integer.'):
            Game(db = self.mock_db, collection = 'c', hardness = 0, questions = -5, username = 'u')

    def test_validate_username_raises_type_error_for_non_string(self):
        '''
        Test that _validate_username raises TypeError for non-string username.
        This method is not called in `__init__`, so we call it directly.
        '''
        # Creating a game (for use in the tests)
        game = Game(db = self.mock_db, collection = 'c', hardness = 0, questions = 1, username = 'validuser')
        
        # Tst 1 - Wrong data type for username
        with self.assertRaisesRegex(TypeError, 'The username argument must be a string.'):
            game._validate_username(123)
        
        # Test 2 - Null data type for username
        with self.assertRaisesRegex(TypeError, 'The username argument must be a string.'):
            game._validate_username(None)

    def test_validate_username_raises_value_error_for_empty_string(self):
        '''
        Test that _validate_username raises ValueError for empty or whitespace-only username.
        '''
        # Creating game for testing
        game = Game(db = self.mock_db, collection = 'c', hardness = 0, questions = 1, username = 'validuser')
        
        # Test 1 - Username that is null string
        with self.assertRaisesRegex(ValueError, 'The username argument cannot be empty or just whitespace.'):
            game._validate_username('')
        
        # Test 2 - Username that is a string with no characters
        with self.assertRaisesRegex(ValueError, 'The username argument cannot be empty or just whitespace.'):
            game._validate_username('   ')

    def test_setup_raises_value_error_if_no_questions_from_db(self):
        '''
        Test that _setup raises ValueError if no questions are returned from the database.
        '''
        # Simulating zero questions
        self.mock_db.get_records.return_value = [] 

        # THIS IS THE CHANGE: Put the Game instantiation inside the assertRaisesRegex block
        with self.assertRaisesRegex(ValueError, 'Failed to retrieve any questions of the appropriate hardness'):
            Game(db = self.mock_db, collection = 'test_collection', hardness = 0,
                 questions = 2, username = 'testuser')


    def test_get_question_before_quiz_setup(self):
        '''
        Test that get_question raises RuntimeError if _quiz is not initialized.
        '''
        # Prevent _setup from running or mock it to not set _quiz
        with patch('backend.quiz.game.Game._setup'): 
            game = Game(db=self.mock_db, collection='c', hardness=0, questions=1, username='u')
            game._quiz = None 

            # THIS IS THE CHANGE: Use a raw string with escaped periods for the regex
            with self.assertRaisesRegex(RuntimeError, r'Quiz has not been initialized\. Call _setup\(\) first\.'):
                game.get_question()

    def test_get_question_delegates_to_quiz(self):
        '''
        Test that get_question correctly delegates to the _quiz object.
        '''
        # Configure _setup to run successfully
        self.mock_np_random_choice.return_value = [0]
        game = Game(db=self.mock_db, collection='test_collection', hardness=0,
                    questions=1, username='testuser')

        # Configure the mock quiz instance's get_question method
        self.mock_quiz_instance.get_question.return_value = ('Mock Q text', ['Opt1', 'Opt2'])

        q_text, options = game.get_question()

        # Test - Check for correct question and options
        self.assertEqual(q_text, 'Mock Q text')
        self.assertEqual(options, ['Opt1', 'Opt2'])
        self.mock_quiz_instance.get_question.assert_called_once()

    def test_check_answer_before_quiz_setup(self):
        '''
        Test that check_answer raises RuntimeError if _quiz is not initialized.
        '''
        with patch('backend.quiz.game.Game._setup'):
            # ... Creating the quiz
            game = Game(db = self.mock_db, collection = 'c', hardness = 0, questions = 1, username = 'u')
            
            # ... Setting quiz object to null
            game._quiz = None 

            # THIS IS THE CHANGE: Use a raw string with escaped periods for the regex
            with self.assertRaisesRegex(RuntimeError, r'Quiz has not been initialized\. Call _setup\(\) first\.'):
                game.check_answer(0)

    def test_check_answer_delegates_to_quiz(self):
        '''
        Test that check_answer correctly delegates to the _quiz object.
        '''
        self.mock_np_random_choice.return_value = [0]
        game = Game(db=self.mock_db, collection='test_collection', hardness=0,
                    questions=1, username='testuser')

        # Configure the mock quiz instance's check_answer method
        self.mock_quiz_instance.check_answer.return_value = True

        result = game.check_answer(0)

        self.assertTrue(result)
        self.mock_quiz_instance.check_answer.assert_called_once_with(0)

    def test_store_score_before_quiz_setup(self):
        '''
        Test that store_score raises RuntimeError if _quiz is not initialized.
        '''
        with patch('backend.quiz.game.Game._setup'):
            game = Game(db=self.mock_db, collection='c', hardness=0, questions=1, username='u')
            game._quiz = None

            # THIS IS THE CHANGE: Use a raw string with escaped periods for the regex
            with self.assertRaisesRegex(RuntimeError, r'Quiz has not been initialized\.\s*'):
                game.store_score()

    def test_store_score_without_username_set(self):
        '''
        Test that store_score raises ValueError if username is not set.
        '''
        self.mock_np_random_choice.return_value = [0]
        game = Game(db=self.mock_db, collection='c', hardness=0, questions=1, username='validuser')
        game._username = None # Manually unset username after init

        with self.assertRaisesRegex(ValueError, 'Username is not set...'):
            game.store_score()

    def test_store_score_success(self):
        '''
        Test that store_score correctly retrieves score, formats data, and calls add_record.
        '''
        self.mock_np_random_choice.return_value = [0]
        game = Game(db=self.mock_db, collection='test_collection', hardness=0,
                    questions=1, username='testuser')

        # Configure mock quiz score
        self.mock_quiz_instance.get_score.return_value = 5 # Quiz score is 5

        # Use patch.object to capture print output
        with patch('builtins.print') as mock_print:
            game.store_score()

            # Verify score calculation: 5 * 10 = 50
            self.mock_quiz_instance.get_score.assert_called_once()
            self.mock_db.add_record.assert_called_once_with(
                collection_name='quiz_scores',
                record={'username': 'testuser', 'score': 50}
            )
            mock_print.assert_called_once_with('Score for testuser (50) stored successfully.')

    def test_store_score_database_failure(self):
        '''
        Test that store_score handles database exceptions and re-raises them.
        '''
        self.mock_np_random_choice.return_value = [0]
        game = Game(db=self.mock_db, collection='test_collection', hardness=0,
                    questions=1, username='testuser')

        self.mock_quiz_instance.get_score.return_value = 5
        self.mock_db.add_record.side_effect = Exception('DB connection error')

        with patch('builtins.print') as mock_print:
            with self.assertRaisesRegex(Exception, 'DB connection error'):
                game.store_score()

            mock_print.assert_called_once_with('ERROR: Failed to store score for testuser. Reason: DB connection error')

# This block allows running the tests directly from the file
if __name__ == '__main__':
    unittest.main()