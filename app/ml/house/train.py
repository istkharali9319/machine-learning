import numpy as np
from sklearn.linear_model import LinearRegression
import pickle
import os

# area and bedrooms data
X = np.array([
    [1000, 2],
    [1500, 3],
    [1800, 4],
    [2000, 5],
    [2500, 6]
])

# price
Y = np.array([20000, 30000, 40000, 50000, 60000])

model = LinearRegression()
model.fit(X, Y)

_dir = os.path.dirname(__file__)
with open(os.path.join(_dir, "model.pkl"), "wb") as f:
    pickle.dump(model, f)

print("Model Trained & Saved")
