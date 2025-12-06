# Python
import os
import warnings
warnings.simplefilter(action='ignore', category=FutureWarning)
import pandas as pd
import numpy as np
from datetime import datetime
from scipy.stats import zscore
from sklearn.cluster import KMeans
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsRegressor
import pickle


# Paths
data_path = r"C:\python_workspace\project_deamon\data\cm_data.csv"
output_csv = r"C:\python_workspace\project_deamon\data\cm_data_final.csv"
pickle_path = r"C:\python_workspace\project_deamon\picklefiles\cm_model.pkl"

# Read data with d1_date as datetime and index
df = pd.read_csv(data_path)
d1=df
df['d1_date'] = pd.to_datetime(df['d1_date'])
df = df.sort_values('d1_date').set_index('d1_date')

# Create new date features
df['d1_date_dm'] = df.index.day
df['d1_date_dw'] = df.index.dayofweek

# List of numeric columns for which zscore are computed
cols_z = ['cm1_close','cm_chg','delper','tqdq','ttltrfvald1','ttltrfvalavg','d1_mf','d1_del_mf']
for col in cols_z:
    df[col + '_z'] = zscore(df[col].values)

# Create feature set 1 and 2
features_fs1 = ['cm1_close','cm_chg','delper','tqdq','ttltrfvald1','ttltrfvalavg','d1_mf','d1_del_mf']
fs1_cols = ['d1_date_dm','d1_date_dw'] + features_fs1
feature_set1 = df.reset_index()[['d1_date'] + fs1_cols]

features_fs2_z = [col + '_z' for col in features_fs1 if col != 'cm1_close']  # exclude cm1_close because we want raw for prediction
# In feature set2, we keep cm1_close raw. Also include cm1_chg_z for target modeling.
fs2_cols = ['d1_date_dm','d1_date_dw','cm1_close'] + ['cm_chg_z'] + features_fs2_z
feature_set2 = df.reset_index()[['d1_date'] + fs2_cols]

# Save the final dataframe (merging feature_set1 and feature_set2 if needed)
final_df = pd.merge(feature_set1, feature_set2, on='d1_date', suffixes=('_fs1','_fs2'))
final_df.to_csv(output_csv, index=False)

# Clustering with KMeans for feature set 1 groups (using only numeric features)
kmeans_fs1 = KMeans(n_clusters=3, random_state=42)
feature_set1['cluster_fs1'] = kmeans_fs1.fit_predict(feature_set1[fs1_cols])

# Clustering with KMeans for feature set 2 groups
kmeans_fs2 = KMeans(n_clusters=3, random_state=42)
feature_set2['cluster_fs2'] = kmeans_fs2.fit_predict(feature_set2[fs2_cols[1:]])  # exclude d1_date from clustering

# Filter dataset where d1_date <= '08-05-25' (DD-MM-YY => 08 May 2025)
# First, convert the string to datetime using dayfirst=True.
cutoff_date = datetime.strptime("08-05-25", "%d-%m-%y")
filtered_df = df.reset_index()[df.reset_index()['d1_date'] <= cutoff_date]

# Split the filtered dataset by index proportion: 70% train, 25% test, 4% validation
n = len(filtered_df)
train_end = int(0.70 * n)
test_end = train_end + int(0.25 * n)
train_df = filtered_df.iloc[:train_end]
test_df = filtered_df.iloc[train_end:test_end]
val_df = filtered_df.iloc[test_end:]

# Prepare training data for KNN using feature_set2 data
# We use predictors: d1_date_dm, d1_date_dw, delper_z, tqdq_z, ttltrfvald1_z, ttltrfvalavg_z, d1_mf_z, d1_del_mf_z
# and targets: cm1_chg and cm1_close.
fs2_full = df.reset_index()[['d1_date','d1_date_dm','d1_date_dw',
                              'cm1_close','cm_chg_z','delper_z','tqdq_z',
                              'ttltrfvald1_z','ttltrfvalavg_z','d1_mf_z','d1_del_mf_z']]
fs2_full = fs2_full.sort_values('d1_date')
fs2_filtered = fs2_full[fs2_full['d1_date'] <= cutoff_date]

X = fs2_filtered[['d1_date_dm','d1_date_dw','delper_z','tqdq_z','ttltrfvald1_z','ttltrfvalavg_z','d1_mf_z','d1_del_mf_z']]
y = fs2_filtered[['cm_chg_z']].copy()
# Also add cm1_close as second target to build a multioutput model
y['cm1_close'] = fs2_filtered['cm1_close']

# Since the split is by index order for time series, we will split manually.
n_model = len(X)
train_end = int(0.70 * n_model)
test_end = train_end + int(0.25 * n_model)
X_train, X_test, X_val = X.iloc[:train_end], X.iloc[train_end:test_end], X.iloc[test_end:]
y_train, y_test, y_val = y.iloc[:train_end], y.iloc[train_end:test_end], y.iloc[test_end:]

# Create and train a multi-output KNN regressor
knn = KNeighborsRegressor(n_neighbors=5)
knn.fit(X_train, y_train)

# Save the model
os.makedirs(os.path.dirname(pickle_path), exist_ok=True)
with open(pickle_path, "wb") as f:
    pickle.dump(knn, f)

# List highest correlated features with cm1_close and cm1_chg from feature set 1
corr_matrix = feature_set1[fs1_cols].corr()
corr_cm1_close = corr_matrix['cm1_close'].drop('cm1_close').abs().sort_values(ascending=False)
corr_cm1_chg = corr_matrix['cm_chg'].drop('cm_chg').abs().sort_values(ascending=False)
print("Highest correlations with cm1_close:")
print(corr_cm1_close)
print("Highest correlations with cm_chg:")
print(corr_cm1_chg)

# Predict for d1_date in range 2023-05-06 to 2023-05-16 using the saved model
predict_start = pd.to_datetime("2025-05-06")
predict_end = pd.to_datetime("2025-05-23")
predict_df = fs2_full[(fs2_full['d1_date'] >= predict_start) & (fs2_full['d1_date'] <= predict_end)]
X_pred = predict_df[['d1_date_dm','d1_date_dw','delper_z','tqdq_z','ttltrfvald1_z','ttltrfvalavg_z','d1_mf_z','d1_del_mf_z']]

with open(pickle_path, "rb") as f:
    loaded_knn = pickle.load(f)
predictions = loaded_knn.predict(X_pred)
predict_df['pred_cm1_chg'] = predictions[:, 0]
predict_df['pred_cm1_close'] = predictions[:, 1]
print("Predictions for d1_date 2023-05-06 to 2023-05-23:")
print(predict_df[['d1_date','pred_cm1_chg','pred_cm1_close']])
print("Actuals for d1_date 2023-05-06 to 2023-05-23:")
print(d1[(d1['d1_date'] >= predict_start) & (d1['d1_date'] <= predict_end)][['d1_date','cm_chg','cm1_close']])
