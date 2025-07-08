# api.py
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from pydantic import BaseModel
from typing import Optional

# Adjust imports based on your actual file structure
from utils.iam import IAM
from utils.user import User

# Pydantic models for request/response bodies
class UserCreateRequest(BaseModel):
    username   : str             # Username of the user who is playing the game
    password   : str             # Users password (N.B - This will be encrypted)
    first_name : str             # User's first name
    last_name  : str             # User's last name
    admin      : bool = False    # Default to False for new registrations (i.e. not an admin)

class UserResponse(BaseModel):
    username      : str                  # Username (as with creation)
    admin         : bool                 # Boolean to specify if they are an admin
    full_name     : Optional[str] = None # First name of user (not a requirement to show first name)
    last_name     : Optional[str] = None # Last name of user (not a requirement to show last name)

class Token(BaseModel):
    access_token : str                  # Name of token returned to front end
    token_type   : str = 'bearer'       # Using a bearer token

# Creating the authorisation scheme
oauth2_scheme = OAuth2PasswordBearer(tokenUrl = '/token')

# Create an API router
router = APIRouter()

# Dependency to get the IAM instance (will be provided by the main app)
def get_iam(iam: IAM = Depends(lambda: None)) -> IAM:
    '''
    Returns the IAM class. This dependency is designed to be overridden
    by the main application's dependency injector to provide a real IAM instance.

    Input args:
    - iam (IAM) : IAM that will be overridden by the main app.

    Return:
    - (IAM) : Current IAM instance.
    '''
    # Checking if global IAM has already been set
    if iam is None:
        raise RuntimeError("IAM instance not provided to API router.")

    # Else, returning the IAM
    return iam

@router.post('/token', response_model=Token)
async def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends(), iam: IAM = Depends(get_iam)):
    '''
    Authenticates a user and returns an access token.
    This endpoint is designed to be compatible with OAuth2 password flow.

    Input args:
    - form_data (OAuth2PasswordRequestForm) : Inputs from the front-end specifying username and password
    - iam (IAM)                             : Dependency-injected IAM instance
    '''
    # Retrieving the username and password from the front end
    username = form_data.username
    password = form_data.password

    # Checking if this is a valid user
    # iam.check_user now gracefully handles internal DB errors by returning False.
    if not iam.check_user(username = username, password = password):
        raise HTTPException(
            status_code  = status.HTTP_401_UNAUTHORIZED,
            detail       = 'Incorrect username or password',
            headers      = {'WWW-Authenticate': 'Bearer'},
        )

    # Get the user profile after successful check
    # iam.get_user now gracefully handles internal DB errors or missing data by returning None.
    user = iam.get_user(username=username)

    # Unhandled error whereby something has gone wrong to upset the retrieval
    # This check remains important for unexpected scenarios where check_user passed but get_user failed.
    if not user:
        raise HTTPException(
            status_code = status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail      = 'User found during verification but not during login. Internal error.',
        )

    # In this simple example, the access_token is the username
    # In a real application, you would generate a JWT here.
    access_token = username
    return {'access_token': access_token, 'token_type': 'bearer'}

@router.post('/register', response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register_user(user_data: UserCreateRequest, iam: IAM = Depends(get_iam)):
    '''
    Registers a new user after checking suitability of username and password.

    Input args:
    - user_data (UserCreateRequest) : Form data about the user
    - iam (IAM)                     : Set-up IAM registration form
    '''
    # Check - Is this a suitable username and password?
    # - It may be that username is taken
    # - It may also be that the password is not appropriate
    # iam.is_suitable now explicitly returns (bool, str) and handles internal DB errors gracefully.
    is_suitable, message = iam.is_suitable(user_data.username, user_data.password)

    # Reporting that a username/password is not suitable
    if not is_suitable:
        raise HTTPException(
            status_code = status.HTTP_400_BAD_REQUEST,
            detail      = message,
        )

    # Call create_user and check its explicit tuple return (True/False, message)
    # iam.create_user now explicitly returns a tuple and handles internal errors gracefully.
    registration_success, registration_message = iam.create_user(
        username   = user_data.username,
        password   = user_data.password,
        first_name = user_data.first_name,
        last_name  = user_data.last_name,
        admin      = user_data.admin
    )

    if not registration_success:
        # If create_user explicitly failed (e.g., internal hashing error, or database add error)
        raise HTTPException(
            status_code = status.HTTP_500_INTERNAL_SERVER_ERROR, # Using 500 for internal errors
            detail      = f'Registration failed: {registration_message}',
        )

    # Fetch the newly created user to return in the response
    # iam.get_user now returns None on DB errors/missing user
    new_user = iam.get_user(user_data.username)
    if not new_user:
        raise HTTPException(
            status_code = status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail      = 'User registered but could not be retrieved post-registration. Internal error.',
        )

    # Else, returning the user that has been created
    # Ensure User.to_dict() is compatible with UserResponse Pydantic model
    return new_user.to_dict()


# Dependency to get the current authenticated user
async def get_current_user(token : str = Depends(oauth2_scheme), iam: IAM = Depends(get_iam)) -> User:
    '''
    Dependency that retrieves the current authenticated user based on the token.

    Input args:
    - token (str) : Current access token (This is the current username in this simplified example)
    - iam (IAM)   : Dependency-injected IAM instance

    Return:
    - (User) : Actual user profile of person logged in
    '''
    # In this simple example, the token is the username
    # In a real application, you would decode a JWT here.
    username = token

    # This part assumes your 'token' *is* the username, which is a simplification.
    # iam.get_user now gracefully handles internal DB errors or missing data by returning None.
    user = iam.get_user(username = username)

    # If no user returned (e.g., user not found, or DB error during retrieval),
    # raise 401 Unauthorized for credential validation failure.
    if not user:
        raise HTTPException(
            status_code = status.HTTP_401_UNAUTHORIZED,
            detail      = 'Could not validate credentials',
            headers     = {'WWW-Authenticate': 'Bearer'},
        )
    # Else, returning the user
    return user

@router.get('/users/me', response_model=UserResponse)
async def read_users_me(current_user: User = Depends(get_current_user)):
    '''
    Retrieves information about the currently authenticated user.
    This endpoint is protected and requires a valid token.

    Input args:
    - current_user (User) : User profile of the person who has signed in

    Return:
    - (dict) : User profile
    '''
    # current_user is already a User object from the dependency
    return current_user.to_dict()

@router.get('/protected_data')
async def get_protected_data(current_user: User = Depends(get_current_user)):
    '''
    Retrieves protected information about the user. This indicates
    that a login has taken place.

    Input args:
    - current_user (User) : Set up user profile

    Return:
    - (dict) : Profile of logged in user
    '''
    return {"message": f"Hello, {current_user.get_username()}! This is protected data."}