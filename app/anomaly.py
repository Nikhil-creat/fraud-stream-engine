import numpy as np
from sklearn.ensemble import IsolationForest
rng = np.random.default_rng(1)
# synthetic baseline: amount, seconds since previous transaction
model = IsolationForest(random_state=1, contamination=0.01).fit(
    np.c_[np.log1p(rng.uniform(10, 500, 3000)), np.log1p(rng.uniform(60, 86400, 3000))])
def unusual(amount, gap):
    return model.predict([[np.log1p(amount), np.log1p(max(gap, 0))]])[0] == -1
