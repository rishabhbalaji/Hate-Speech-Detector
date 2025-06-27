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
