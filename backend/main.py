
import os
from dotenv import load_dotenv
from utils.iam import IAM
from utils.database import Database

# Ensrung we're at the root of the project
project_root = ''

# Constructin the path of the environment variable 
dotenv_path =  'credentials.env'

# Connecting to the correct environment path
load_dotenv(dotenv_path = dotenv_path)

# Retrieving properties of username
db_password = os.getenv('DB_PASSWORD')
db_string   = os.getenv('DB_STRING')

# Putting the password in the string
db_string = db_string.replace('<db_password>', db_password)

# Name of my database
db_name = 'Hate_App'
    
# Creating the database object
db = Database(connection_string = db_string, db_name = db_name)

# Creating the IAM
iam = IAM(db = db)

# Adding user
#print(iam.is_suitable(username = 'tom123', password = 'hello123'))
iam.create_user(username = 'test1234', password = 'test1234', first_name = 'Joe', last_name = 'Bloggs', admin = False)