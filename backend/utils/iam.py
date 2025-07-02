# Importing database functionality
from utils.database import Database

# Importing user class
from utils.user import User

# Regular expressions 
# - Used to check if passwords meet various conditions
import re

# Ability to check / hash passwords
import bcrypt

# Functionality to determine environment variables
import os
from dotenv import load_dotenv
from pathlib import Path

class IAM:
    '''
    Identity and access management
    tool that logs a user in
    '''
    # Properties of the object
    db            = None    # Stores the data object
    db_collection = 'user'  # Name of collection where users are stored

    # Query to retrieve a user
    def __init__(self, db : Database) -> None:
        '''
        Sets up the database for logging in
        and out, as well as registration

        Input args:
        - db (Database) : Database object for use

        Return:
        - None
        '''
        # Storing the database
        self.db = db

    def _hash_password(self, password : str) -> str:
        '''
        Hashes a password using the bcrypt library

        Input args:
        - password (str) : Password to check

        Return:
        - (str) : Hashed passwords
        '''
        # Performing the hashing
        return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
    
    def _check_hashed_password(self, password : str, hashed_password : str) -> bool:
        '''
        Checks if the hashed password matches the
        password that has been passed

        Input args:
        - password (str)        : Candidate password provided
        - hashed_password (str) : Actual password that has been hashed
        
        '''
        return bcrypt.checkpw(password.encode('utf-8'), hashed_password)
    
    def _check_hashed_password(self, password : str, hashed_password : str) -> bool:
        '''
        Checks if a password matches a hashed password.

        Inputs args:
        - password (str) : Candidate password
        - hashed_password (str) : Actual password, hashed

        Return:
        - (bool) : True if password is correct
        '''
        return bcrypt.checkpw(password.encode('utf-8'), hashed_password)

    def check_user(self, username : str, password : str) -> bool:
        '''
        Checks if the provided username and password are correct.

        Args:
            username (str): The username to check.
            password (str): The plain-text password to check.

        Returns:
            bool: True if the username and password are correct, False otherwise.
        '''
        # Constructing the query
        user_query = {'username' : username}

        # Check 1 - Is the username correct?
        users = self.db.get_records(collection_name = self.db_collection, query = user_query)

        # ... If there was a user
        if len(users) > 0:

            # Retrieving the 1st record (the record)
            user_data = users[0]

            # Checking the user's password
            if self._check_hashed_password(password, user_data['password']):
                return True
        
        # Else, user will be false
        return False
    
    def get_user(self, username : str) -> User:
        '''
        Retrieves a User object if the username exists.

        Args:
        - username (str): The username to retrieve.

        Returns:
        - User or None: A User object if the user exists, None otherwise.
        '''
        # Query to search the data
        query_user = {'username' : username}

        # Querying the user
        user_data = self.db.get_records(self.db_collection, query = query_user)

        # Checking if user has been retrieved
        if len(user_data) > 0:

            # Extracting a user
            user = user_data[0]

            # Creating a user
            user_profile = User(username = user['username'], first_name = user['first_name'],
                                last_name = user['last_name'], admin = user['admin'])
            
            # Returning the user profile
            return user_profile
        
        # ... Else, returning a None object
        return None
    
    def is_suitable(self, username : str, password : str) -> tuple:
        '''
        Checks if a username and password meet the suitability requirements.

        Input args:
        - username (str) : Candidate username
        - password (str) : Candidate password

        Retun:
        - (bool) : True if username is suitable and available, and password
        - (str)  : User message that can be used as a warning message

        Requirements:
        - Username:
            - At least 3 characters long.
            - Only alphanumeric characters and underscores.
            - Must be unique in the database.
        - Password:
            - At least 8 characters long.
            - Contains at least one uppercase letter.
            - Contains at least one lowercase letter.
            - Contains at least one digit.
            - Contains at least one special character (e.g., !@#$%^&*()).
        '''
        # Username suitability checks
        if len(username) < 3:
            return False, 'Username must be at least 3 characters long.'
        if not re.fullmatch(r'^[a-zA-Z0-9_]+$', username):
            return False, 'Username can only contain alphanumeric characters and underscores.'

        # Check for username uniqueness
        user_query = {'username' : username}
        users      = self.db.get_records(self.db_collection, query = user_query)
        if len(users) > 0:
            return False, 'Username is not available'

        # Password suitability checks
        if len(password) < 8:
            return False, 'Password must be at least 8 characters long.'
        if not re.search(r'[A-Z]', password):
            return False, 'Password must contain at least one uppercase letter.'
        if not re.search(r'[a-z]', password):
            return False, 'Password must contain at least one lowercase letter.'
        if not re.search(r'\d', password):
            return False, 'Password must contain at least one digit.'
        if not re.search(r'[!@#$%^&*()]', password):
            return False, 'Password must contain at least one special character (!@#$%^&*()).'

        # Else, we have returned to the end
        return True, ''
    
    def create_user(self, username : str, password : str, first_name : str,
                    last_name : str, admin : bool) -> None:
        '''
        Creates a new user record in the database after checking suitability.

        Args:
            username (str): The username for the new user.
            password (str): The plain-text password for the new user.

        Returns:
            tuple: (bool, str) - True and "User created successfully" if successful,
                   False and an error message otherwise.
        '''
        # Hashing the password for user
        hashed_password = self._hash_password(password)

        # Constructing the user dictionary
        user_dict = {
            'username'   : username,
            'password'   : hashed_password,
            'first_name' : first_name,
            'last_name'  : last_name,
            'admin'      : admin
        }
        # Adding the user
        self.db.add_record(collection_name = self.db_collection, record = user_dict)

    

