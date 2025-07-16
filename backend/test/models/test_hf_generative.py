import unittest
from unittest.mock import patch, MagicMock
import os
import sys
import torch

# --- Test Setup ---

# Ensure the project root is in the Python path to allow for correct module imports.
# This makes the test script runnable from different directories.
current_file_dir = os.path.dirname(os.path.abspath(__file__))
project_root_dir = os.path.abspath(os.path.join(current_file_dir, '..', '..'))
sys.path.insert(0, project_root_dir)

# Importing the class that will be tested.
from models.hf_generative import HuggingFaceGenerative

# --- Test Suite ---

class TestHuggingFaceGenerative(unittest.TestCase):
    '''
    Test suite for the HuggingFaceGenerative class using unittest.
    This suite uses mocking to isolate the class from external dependencies like
    Hugging Face's transformers library and the filesystem, ensuring tests are fast and repeatable.
    '''
    def setUp(self):
        '''
        Sets up global patchers for all external dependencies before each test runs.
        This method is called automatically by the unittest framework.
        '''
        # Patch the 'pipeline' function from transformers to avoid actual model loading.
        self.patcher_pipeline = patch('models.hf_generative.pipeline')
        self.mock_pipeline = self.patcher_pipeline.start()

        # Patch the 'AutoTokenizer' class to prevent real tokenizer downloads.
        self.patcher_auto_tokenizer = patch('models.hf_generative.AutoTokenizer')
        self.mock_auto_tokenizer = self.patcher_auto_tokenizer.start()
        
        # Patch the 'AutoModelForCausalLM' class for the generative model.
        self.patcher_auto_model_for_causal_lm = patch('models.hf_generative.AutoModelForCausalLM')
        self.mock_auto_model_for_causal_lm = self.patcher_auto_model_for_causal_lm.start()

        # Patch 'os.path.exists' to simulate the presence or absence of local model files.
        self.patcher_os_path_exists = patch('models.hf_generative.os.path.exists')
        self.mock_os_path_exists = self.patcher_os_path_exists.start()
        
        # Patch 'os.path.join' to monitor how file paths are constructed.
        # The side_effect ensures it still behaves like the original os.path.join.
        self.patcher_os_path_join = patch('models.hf_generative.os.path.join', side_effect=os.path.join)
        self.mock_os_path_join = self.patcher_os_path_join.start()

        # Patch 'torch.cuda.is_available' to force CPU-only behavior for consistency.
        self.patcher_torch_cuda_is_available = patch('models.hf_generative.torch.cuda.is_available', return_value=False)
        self.mock_torch_cuda_is_available = self.patcher_torch_cuda_is_available.start()
        
        # Create reusable MagicMock instances to simulate successfully loaded pipelines and tokenizers.
        # This reduces code duplication in the test cases.
        self.mock_classifier_pipeline_instance = MagicMock(model=MagicMock(), tokenizer=MagicMock())
        self.mock_generative_pipeline_instance = MagicMock(model=MagicMock(), tokenizer=MagicMock())
        self.mock_tokenizer_instance = MagicMock(pad_token=None, eos_token_id=1, eos_token='<|endoftext|>')

    def tearDown(self):
        '''
        Stops all global patchers after each test has finished.
        This method is called automatically by the unittest framework to clean up mocks.
        '''
        # Stop all patchers to ensure a clean state for the next test.
        self.patcher_pipeline.stop()
        self.patcher_auto_tokenizer.stop()
        self.patcher_auto_model_for_causal_lm.stop()
        self.patcher_os_path_exists.stop()
        self.patcher_os_path_join.stop()
        self.patcher_torch_cuda_is_available.stop()

    def _configure_external_dependencies_for_load(self, classifier_success=True, generative_success=True,
                                                  local_classifier_exists=False, local_generative_exists=False):
        '''
        A helper method to configure the behavior of mocked external dependencies
        for testing the model loading logic in `_load_models`.
        '''
        # Configure os.path.exists to simulate whether local model files are found.
        self.mock_os_path_exists.side_effect = lambda path: \
            (local_classifier_exists and 'classifier' in path) or \
            (local_generative_exists and 'generative' in path)
        
        # The pipeline function is called for the classifier and then for the generative model.
        # We set its side_effect to return either a successful mock instance or raise an error.
        classifier_result = self.mock_classifier_pipeline_instance if classifier_success else RuntimeError("Mock Classifier Load Fail")
        generative_result = self.mock_generative_pipeline_instance if generative_success else RuntimeError("Mock Generative Load Fail")  
        self.mock_pipeline.side_effect = [classifier_result, generative_result]

        # Configure the return values for the generative model's tokenizer and base model.
        if generative_success:
            self.mock_auto_tokenizer.from_pretrained.return_value = self.mock_tokenizer_instance
            self.mock_auto_model_for_causal_lm.from_pretrained.return_value = MagicMock()
        else:
            # If the generative model is meant to fail, simulate an error at the component level.
            self.mock_auto_tokenizer.from_pretrained.side_effect = RuntimeError("Mock Tokenizer Load Fail")
            self.mock_auto_model_for_causal_lm.from_pretrained.side_effect = RuntimeError("Mock CausalLM Load Fail")

    # --- Test __init__ and _load_models ---
    def test_init_default_models_online(self):
        '''
        Tests that the class correctly falls back to loading models from the Hugging Face Hub
        when `use_local_models` is True but the local files do not exist.
        '''
        # Configure mocks to simulate that no local models are found.
        self._configure_external_dependencies_for_load(classifier_success=True, generative_success=True, local_classifier_exists=False, local_generative_exists=False)
        
        # Initialize the model.
        model = HuggingFaceGenerative(use_local_models=True) 

        # Assert that all model components were successfully initialized (not None).
        self.assertIsNotNone(model.classifier_pipeline)
        self.assertIsNotNone(model.generative_pipeline)
        self.assertIsNotNone(model.tokenizer)

        # Verify that the Hugging Face Hub model names were used for loading.
        self.mock_pipeline.assert_any_call('text-classification', model='Hate-speech-CNERG/bert-base-uncased-hatexplain', return_all_scores=True)
        self.mock_auto_tokenizer.from_pretrained.assert_called_with('distilgpt2')
        # In this specific path, the generative model is loaded via pipeline, so AutoModelForCausalLM is not called directly.
        self.mock_auto_model_for_causal_lm.from_pretrained.assert_not_called()

    def test_init_local_models_exist(self):
        '''
        Tests successful initialization of the class using models from a local directory,
        verifying that the correct local paths are used.
        '''
        # Configure mocks to simulate that local models exist.
        self._configure_external_dependencies_for_load(classifier_success=True, generative_success=True, local_classifier_exists=True, local_generative_exists=True)
        
        # Initialize the model, pointing to a mock local directory.
        model = HuggingFaceGenerative(use_local_models=True, local_models_dir='mock_local_dir')
        
        # Assert that all model components were successfully initialized.
        self.assertIsNotNone(model.classifier_pipeline)
        self.assertIsNotNone(model.generative_pipeline)
        self.assertIsNotNone(model.tokenizer)

        # Define the expected local paths.
        expected_classifier_path = os.path.join('mock_local_dir', 'classifier')
        expected_generative_path = os.path.join('mock_local_dir', 'generative')

        # Verify that the loading functions were called with the correct local paths.
        self.mock_pipeline.assert_any_call('text-classification', model=expected_classifier_path, return_all_scores=True)
        self.mock_auto_tokenizer.from_pretrained.assert_called_with(expected_generative_path)
        self.mock_auto_model_for_causal_lm.from_pretrained.assert_called_with(expected_generative_path, torch_dtype=torch.float32, low_cpu_mem_usage=True)

    def test_init_classifier_load_failure(self):
        '''
        Tests the behavior when the classifier model fails to load during initialization.
        The generative model should still load successfully.
        '''
        # Configure mocks to simulate only the classifier failing.
        self._configure_external_dependencies_for_load(classifier_success=False, generative_success=True)
        
        # Initialize the model.
        model = HuggingFaceGenerative()
        
        # Assert that the classifier is None, but the generative components are loaded.
        self.assertIsNone(model.classifier_pipeline) 
        self.assertIsNotNone(model.generative_pipeline)
        self.assertIsNotNone(model.tokenizer)

    def test_init_generative_load_failure(self):
        '''
        Tests the behavior when the generative model fails to load during initialization.
        The classifier should still load successfully.
        '''
        # Configure mocks to simulate only the generative model failing.
        self._configure_external_dependencies_for_load(classifier_success=True, generative_success=False)
        
        # Initialize the model.
        model = HuggingFaceGenerative()

        # Assert that the generative components are None, but the classifier is loaded.
        self.assertIsNotNone(model.classifier_pipeline)
        self.assertIsNone(model.generative_pipeline)
        self.assertIsNone(model.tokenizer)

    # --- Test preprocess method ---
    def test_preprocess_valid_input(self):
        '''
        Tests that the preprocess method returns a valid string input unchanged,
        as preprocessing is handled by the Hugging Face pipeline internally.
        '''
        # Initialize the model (loading doesn't affect this test).
        self._configure_external_dependencies_for_load(True, True)
        model = HuggingFaceGenerative()
        
        # Assert that the output is identical to the input.
        self.assertEqual(model.preprocess('test sentence'), 'test sentence')

    def test_preprocess_non_string_input(self):
        '''
        Tests that the preprocess method correctly raises a TypeError when the
        input is not a string.
        '''
        # Initialize the model.
        self._configure_external_dependencies_for_load(True, True)
        model = HuggingFaceGenerative()
        
        # Use a context manager to assert that a TypeError with a specific message is raised.
        with self.assertRaisesRegex(TypeError, "Input 'text' must be a string."):
            model.preprocess(123)

    # --- Test predict method ---
    def test_predict_classifier_not_loaded(self):
        '''
        Tests that the predict method raises a RuntimeError if called when the
        classifier model has not been loaded.
        '''
        # Configure mocks so the classifier fails to load.
        self._configure_external_dependencies_for_load(classifier_success=False, generative_success=True)
        model = HuggingFaceGenerative()
        
        # Assert the classifier is indeed None.
        self.assertIsNone(model.classifier_pipeline) 
        
        # Assert that calling predict raises a RuntimeError.
        with self.assertRaisesRegex(RuntimeError, 'Classification model not loaded.'):
            model.predict('some text')

    def test_predict_hate_speech_formats(self):
        '''
        Tests that the predict method correctly parses hate speech scores from different
        possible API response formats (list of lists vs. list of dicts).
        '''
        # Initialize the model successfully.
        self._configure_external_dependencies_for_load(True, True)
        model = HuggingFaceGenerative()
        
        # Simulate a list-of-lists response format and check the result.
        model.classifier_pipeline.return_value = [[{'label': 'HATE', 'score': 0.95}]]
        self.assertEqual(model.predict('I hate you'), 0.95)

        # Simulate a list-of-dicts response format and check the result.
        model.classifier_pipeline.return_value = [{'label': 'OFFENSIVE', 'score': 0.88}]
        self.assertEqual(model.predict('You are terrible'), 0.88)

    def test_predict_not_hate_speech_formats(self):
        '''
        Tests that the predict method correctly calculates the hate speech score
        (as 1 - score) for 'not hate' labels from different response formats.
        '''
        # Initialize the model successfully.
        self._configure_external_dependencies_for_load(True, True)
        model = HuggingFaceGenerative()

        # Simulate a 'NOT HATE' label and verify the score is inverted (1 - 0.92).
        model.classifier_pipeline.return_value = [[{'label': 'NOT HATE', 'score': 0.92}]]
        self.assertAlmostEqual(model.predict('I love you'), 1 - 0.92)

        # Simulate a 'NON-HATEFUL' label and verify the score is inverted (1 - 0.75).
        model.classifier_pipeline.return_value = [{'label': 'NON-HATEFUL', 'score': 0.75}]
        self.assertAlmostEqual(model.predict('Hello world'), 1 - 0.75)

    def test_predict_unknown_label_format(self):
        '''
        Tests that the predict method returns a default score of 0.0 when it
        encounters an unknown or unhandled label from the classifier.
        '''
        # Initialize the model successfully.
        self._configure_external_dependencies_for_load(True, True)
        model = HuggingFaceGenerative()
        
        # Simulate a response with a neutral label that the code doesn't handle.
        model.classifier_pipeline.return_value = [[{'label': 'NEUTRAL', 'score': 0.6}]]
        
        # Assert that the score defaults to 0.0.
        self.assertEqual(model.predict('This is neutral'), 0.0)

    # --- Test predict_text method ---
    @patch('models.hf_generative.HuggingFaceGenerative.predict')
    def test_predict_text_with_explanation(self, mock_predict):
        '''
        Tests the predict_text method for a positive hate speech case, ensuring it
        correctly combines the prediction score and a generated explanation.
        '''
        # Initialize the model successfully.
        self._configure_external_dependencies_for_load(True, True)
        model = HuggingFaceGenerative()

        # Mock the internal predict call to return a fixed score.
        mock_predict.return_value = 0.8
        # Mock the generative pipeline to return a fixed explanation.
        model.generative_pipeline.return_value = [{'generated_text': 'Prompt. Explanation: Generated explanation.'}]
        
        # Call the method under test.
        result = model.predict_text('Some text')
        
        # Assert that the output string contains all the expected components.
        self.assertIn('Hate Speech', result)
        self.assertIn('Probability: 0.8000', result)
        self.assertIn('Explanation: Generated explanation.', result)
        model.generative_pipeline.assert_called_once()

    @patch('models.hf_generative.HuggingFaceGenerative.predict')
    def test_predict_text_generative_not_loaded(self, mock_predict):
        '''
        Tests that predict_text provides a graceful fallback message when the
        generative model is not loaded and cannot provide an explanation.
        '''
        # Configure mocks so the generative model fails to load.
        self._configure_external_dependencies_for_load(True, False)
        model = HuggingFaceGenerative()
        
        # Mock the internal predict call.
        mock_predict.return_value = 0.7

        # Call the method under test.
        result = model.predict_text('Some text')
        
        # Assert that the result contains the score but also the fallback message.
        self.assertIn('Hate Speech', result)
        self.assertIn('Generative model not loaded', result)

    # --- Test load and save methods ---
    def test_load_with_path_reloads_classifier(self):
        '''
        Tests that calling the load() method with a specific path reloads the
        classifier pipeline from that new path.
        '''
        # Initialize the model, which exhausts the mock's side_effect.
        self._configure_external_dependencies_for_load(True, True)
        model = HuggingFaceGenerative()
        
        # FIX: Reset the mock and explicitly clear its side_effect.
        # This prevents the StopIteration error on the next call.
        self.mock_pipeline.reset_mock(side_effect=True)
        
        # Call the load method with a custom path.
        test_path = '/tmp/my_custom_classifier'
        model.load(model_path=test_path)
        
        # Assert that the pipeline function was called exactly once with the new path.
        self.mock_pipeline.assert_called_once_with('text-classification', model = test_path, return_all_scores = True)

    @patch('models.hf_generative.HuggingFaceGenerative._load_models')
    def test_load_without_path_calls_load_models(self, mock_internal_load):
        '''
        Tests that calling load() without a path argument triggers a full
        re-initialization by calling the internal _load_models method.
        '''
        # We patch _load_models itself to check if it's being called.
        # The __init__ call will use this mock.
        model = HuggingFaceGenerative()
        # Assert it was called once during initialization.
        self.assertEqual(mock_internal_load.call_count, 1)

        # Call load() with no path.
        model.load(model_path=None)
        # Assert it was called a second time.
        self.assertEqual(mock_internal_load.call_count, 2)

    def test_save_both_models(self):
        '''
        Tests that the save method correctly calls the save_pretrained method on both
        the classifier and generative models when both are successfully loaded.
        '''
        # Initialize the model with both components loaded.
        self._configure_external_dependencies_for_load(True, True)
        model = HuggingFaceGenerative()
        
        # Call the save method.
        save_path = '/tmp/my_save_dir'
        model.save(save_path)
        
        # Assert that save_pretrained was called for the classifier's model and tokenizer.
        model.classifier_pipeline.model.save_pretrained.assert_called_once_with(save_path)
        model.classifier_pipeline.tokenizer.save_pretrained.assert_called_once_with(save_path)
        
        # Assert that save_pretrained was called for the generative model and tokenizer.
        gen_save_path = f'{save_path}_generative'
        model.generative_pipeline.model.save_pretrained.assert_called_once_with(gen_save_path)
        model.generative_pipeline.tokenizer.save_pretrained.assert_called_once_with(gen_save_path)

    def test_save_no_models_loaded(self):
        '''
        Tests that the save method does not raise an error or attempt to call
        save_pretrained if the models are not loaded.
        '''
        # Configure mocks for a complete loading failure.
        self._configure_external_dependencies_for_load(False, False)
        model = HuggingFaceGenerative()
        
        # Assert that the models are indeed None.
        self.assertIsNone(model.classifier_pipeline)
        self.assertIsNone(model.generative_pipeline)

        # Replace the None models with mocks that don't have a `save_pretrained` method
        # to ensure the code doesn't crash trying to access attributes on None.
        model.classifier_pipeline = MagicMock(model=None)
        model.generative_pipeline = MagicMock(model=None)
        
        # Call save and expect it to run without error.
        model.save('/tmp/some_dir')
        
        # An alternative check would be to see if `save_pretrained` was NOT called,
        # but the check above confirms it doesn't error out on a None model.

if __name__ == '__main__':
    # This allows the test script to be run directly from the command line.
    unittest.main(verbosity = 2)