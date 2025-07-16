
import os
from dotenv import load_dotenv
from models.gemini_generative import GeminiHateSpeechModel

# Ensrung we're at the root of the project
project_root = ''

# Constructin the path of the environment variable 
dotenv_path =  'credentials.env'

# Connecting to the correct environment path
load_dotenv(dotenv_path = dotenv_path)

# Extracting the API key
api_key = os.getenv('GEMINI_API_KEY')

# Creating the model
model = GeminiHateSpeechModel(name = 'Gemini-Flash-1.5', api_key = api_key)

# --- Appended Code: Examples of Use ---

print(f"Model '{model.name}' is ready. Starting examples...\n")

# A list of texts to test
texts_to_analyze = [
    "The weather in Cardiff is lovely this afternoon, perfect for a walk in Bute Park.", # Neutral
    "I'm getting really angry with people who don't signal when they drive.", # Borderline/Frustration
    "That new movie was absolutely terrible, a complete waste of time and money.", # Strong Negative Opinion
    "All people from that background are lazy and untrustworthy." # Explicitly Prejudiced Statement
]

# Loop through each text and get a prediction
for i, text in enumerate(texts_to_analyze):
    print(f"--- Analyzing Example {i+1} ---")
    print(f"Input Text: '{text}'")

    # 1. Preprocess the text to create the prompt for the model
    prompt = model.preprocess(text)

    # 2. Get the probability score and the textual explanation
    # The internal caching means the API is only called once per text.
    probability = model.predict(prompt)
    explanation = model.predict_text(prompt)

    # 3. Display the results
    print(f"Hate Speech Probability: {probability:.2f}")
    print(f"Model's Explanation: {explanation}\n")

print("--- All examples complete. ---")