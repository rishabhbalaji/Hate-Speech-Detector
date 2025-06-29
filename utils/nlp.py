# Importing emoji library
# - We are using this functionality because emoji's have sematic relevance
#   and therefore, we should try and keep it for detection
import emoji

# Import regular expressions
# - This is needed to allow us to correct for certain techniques
#   like twitter handles and repeated characters
import re

# Importing ability to detect languages
import langdetect

# Importing language classification system
import iso639

# Importing nltk (and os to locate the data)
import nltk
import os

# Define the relative path to your nltk_data folder from this script's location
# If 'main.py' is in 'root/', and 'nltk_data' is also in 'root/', then:
project_root = os.path.dirname(os.path.abspath(__file__))
nltk_data_dir = os.path.join(project_root, 'nltk_data')

# Add this directory to NLTK's search path
if nltk_data_dir not in nltk.data.path:
  nltk.data.path.append(nltk_data_dir)

def preprocess_for_hate_speech(text : str) -> str:
  '''
  Lightweight preprocessing pipeline optimized for hate speech detection.
  This model has been simplified as transformers can handle lots of the
  quirks that can arise is speech

  Parameters:
  - text (str): Input text to preprocess

  Returns:
  - str: Preprocessed text ready for your prediction algorithm
  '''
  # Error case
  # - If for whatever reason a non-text argument is passed to the algorithm, I am
  #   going to return a null string
  if not isinstance(text, str):
    return ""

  # Correction 1
  # - Rather than leave URLs in the text / speech, I am going to replace
  #   them with a standardised URL token
  text = re.sub(r'https?://\S+|www\.\S+', '[URL]', text)

  # Correction 2
  # - As some of the data sources are tweets, they may have users and hashtags
  # - To correct for this, I am going to put a user token instead and remove hash
  #   tags
  text = re.sub(r'@\w+', '[USER]', text)
  text = re.sub(r'#(\w+)', r'\1', text)  # Convert hashtags to words

  # Correction 3
  # - People may put emojis in their text (particularly if it is a tweet)
  # - Rather than removing them all together, I am going to replace emojis with
  #   there description. This is hopefully advantageous as they covey lots of
  #   emotion
  text = emoji.demojize(text).replace(':', ' ')

  # Handle obfuscation techniques that models might struggle with
  # - Sometimes, users may add additional characters to perhaps put
  #   expletives into text without the content being flagged as a swear word
  # - What I am going to is replace these with the likely character the user
  #   was intending to use
  obfuscation_dict = {
        '0': 'o', '1': 'i', '3': 'e', '4': 'a', '5': 's',
        '6': 'g', '7': 't', '8': 'b', '@': 'a', '$': 's'
  }
  for char, replacement in obfuscation_dict.items():

    # ... Only replacing when it is likely to be an obfuscation
    text = re.sub(r'(?<=[a-zA-Z])' + re.escape(char) + r'(?=[a-zA-Z])', replacement, text)

  # Correction 5 - Repeated characters
  # - Sometimes, users may repeat characters for emphassis
  # - I am going to limit them to 3
  text = re.sub(r'(.)\1{3,}', r'\1\1\1', text)  # Limit to 3 repetitions max

  # Correct 6
  # - Remove extra whitespace
  text = re.sub(r'\s+', ' ', text).strip()

  return text

def detect_language(text : str) -> str:
    '''
    Using the langdetect function to
    predict the language code

    Input args:
    - text (str) : String to be classified

    Return:
    - (str) : Full name of language
    '''
    # Attemtping to performing classification
    try:
        code = langdetect.detect(text = text)
    
    # If error occurs, defaulting to English as majority dataset
    except:
        code = 'en'

    # Determining the language
    try:
       lang = iso639.Language.from_part1(code).name

    # In the event of error, defaulting to English
    except:
       lang = 'English'
    return lang

def preprocess_for_basic_nlp(text : str) -> str:
   '''
   This is an enhanced pre-processing routine
   that is designed specifically for the 
   traditional ML approaches for hate speech
   detection

   Why:
   - Traditional approaches (like TF-IDF) are more
     suspectible to the noise from stop-words and
     casing (in a way that transformers are not so)
    - Therefore, it is necessary to perform additional
      processing to combat this

    Input args:
    - text (str) : Text to process

    Return:
    - (str) Processed string with additional processing
   '''
   # Performing existing processing (which is done on all text)
   text = preprocess_for_hate_speech(text = text)

   # Putting the text in lower case
   text = text.lower()

   # Tokenizing the words 
   words = nltk.tokenize.word_tokenize(text)

   # Establishing the English stop words
   stop_english = set(nltk.corpus.stopwords.words('english'))

   # Filtering out the stop-words
   words = [word for word in words if word not in stop_english]

   # Creating a port lemmetizer
   stemmer = nltk.stem.PorterStemmer()

   # Stemming words
   words = [stemmer.stem(word) for word in words]

   # Creating the sentence
   sentence = ' '.join(words)
   return sentence

if __name__ == '__main__':
   
  sent = 'They should all be sent back to where they came from, this country is for us.'
  print(preprocess_for_basic_nlp(text = sent))






