# Importing the models
from models.sklearn_model import SklearnModel

# Path of the model
path_model = 'models_state/LR_English_TFIDF_TM_20250629.joblib'

# Creating the model
model = SklearnModel(name = 'Logistic Regression')
model.load(model_path = path_model)

# Making a prediction
print(model.predict_text('Kick all those fuckers out.'))