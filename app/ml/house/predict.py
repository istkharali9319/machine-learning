import pickle
import os

_dir = os.path.dirname(__file__)
with open(os.path.join(_dir, "model.pkl"), "rb") as f:
    model = pickle.load(f)

def predict_price(area,bedrooms):
    return model.predict([[area,bedrooms]])[0]
