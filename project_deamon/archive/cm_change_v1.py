import pandas as pd
import numpy as np
from datetime import datetime
from scipy.stats import zscore
from sklearn.cluster import KMeans
from sklearn.neighbors import KNeighborsRegressor, KNeighborsClassifier
from sklearn.metrics import silhouette_score
import seaborn as sns
import matplotlib.pyplot as plt
import pickle
import os

# Read csv from specified folder; parse d1_date column and sort by it
data_path = r'C:\python_workspace\project_deamon\data\cm_data.csv'
df = pd.read_csv(data_path, parse_dates=['d1_date'])
df = df.sort_values('d1_date').set_index('d1_date')

# Create new date features using the index
df['d1_date_dm'] = df.index.day
df['d1_date_dw'] = df.index.dayofweek

# Compute zscores for specified columns and save them with _z appended
cols_z = ['cm_chg', 'delper', 'tqdq', 'ttltrfvald1', 'ttltrfvalavg', 'd1_mf', 'd1_del_mf']
for col in cols_z:
    df[col + '_z'] = zscore(df[col])

# Split data into training (70%), testing (25%), validation (4%) and prediction (last 1%)
n = len(df)
train_end = int(0.70 * n)
test_end = train_end + int(0.25 * n)
val_end = test_end + int(0.04 * n)
pred_start = val_end

df_train = df.iloc[:train_end]
df_test = df.iloc[train_end:test_end]
df_val = df.iloc[test_end:val_end]
df_pred = df.iloc[pred_start:]

# Function to assign KMeans groups and map clusters to low, medium, high
def assign_group(series):
    X = series.values.reshape(-1, 1)
    km = KMeans(n_clusters=3, random_state=42)
    labels = km.fit_predict(X)
    centers = km.cluster_centers_.ravel()
    order = np.argsort(centers)
    mapping = {order[0]: 'low', order[1]: 'medium', order[2]: 'high'}
    return pd.Series([mapping[label] for label in labels], index=series.index)

# Group the columns: cm1_close, cm_chg and the computed zscore columns
grp_cols = ['cm1_close', 'cm_chg'] + [col + '_z' for col in cols_z]
for col in grp_cols:
    df[col + '_grp'] = assign_group(df[col])

# Save the final dataframe to file
df.to_csv(r'cm_data_final.csv')

# Prepare features for KNN regressor prediction: day features and zscore columns
features = ['d1_date_dm', 'd1_date_dw'] + [col + '_z' for col in cols_z]
X_train = df_train[features]
y_train = df_train[['cm1_close']]

# Train KNN regressor and save the model
knn_reg = KNeighborsRegressor(n_neighbors=5)
knn_reg.fit(X_train, y_train)
with open('cm_model.pkl', 'wb') as f:
    pickle.dump(knn_reg, f)

print(features)
# Create a correlation matrix by converting the index to its ordinal value
df_corr = df.copy()
df_corr['d1_date_ord'] = df_corr.index.map(datetime.toordinal)
corr_matrix = df_corr.corr()

# Plot heatmap for correlations with d1_date_ord and cm1_close
# plt.figure(figsize=(10,8))
# sns.heatmap(corr_matrix.loc[['d1_date_ord', 'cm1_close']], annot=True, cmap='coolwarm')
# plt.title('Correlation Matrix Heatmap')
# plt.show()

# List the highest correlated features with cm1_close and with d1_date_ord separately
corr_cm1_close = corr_matrix['cm1_close'].drop('cm1_close').abs().sort_values(ascending=False)
corr_date = corr_matrix['d1_date_ord'].drop('d1_date_ord').abs().sort_values(ascending=False)
print("Highest correlated features with cm1_close:")
print(corr_cm1_close.head(5))
print("\nHighest correlated features with d1_date:")
print(corr_date.head(5))

# Cluster the zscores of tqdq, delper, ttltrfvald1, ttltrfvalavg along with cm_chg_z
cluster_features = ['cm_chg_z', 'tqdq_z', 'delper_z', 'ttltrfvald1_z', 'ttltrfvalavg_z','d1_date_dm', 'd1_date_dw']
X_cluster = df[cluster_features]
kmeans_cluster = KMeans(n_clusters=3, random_state=42)
cluster_labels = kmeans_cluster.fit_predict(X_cluster)
df['cluster_label'] = cluster_labels

# Print number of clusters and silhouette score
sil_score = silhouette_score(X_cluster, cluster_labels)
print("\nNumber of clusters:", len(np.unique(cluster_labels)))
print("Silhouette score:", sil_score)

# Optionally, train a KNN classifier using the cluster labels (if needed)
knn_clf = KNeighborsClassifier(n_neighbors=5)
knn_clf.fit(X_cluster, cluster_labels)

# Save the clustering model in the specified folder
pickle_folder = r'C:\python_workspace\project_deamon\picklefiles'
os.makedirs(pickle_folder, exist_ok=True)
cluster_pickle_path = os.path.join(pickle_folder, 'cm_cluster.pkl')
with open(cluster_pickle_path, 'wb') as f:
    pickle.dump(kmeans_cluster, f)

# Predict cm_chg and cm1_close using the saved regression model for a given date range
df_reset = df.reset_index()
mask = (df_reset['d1_date'] >= pd.to_datetime('2023-05-06')) & (df_reset['d1_date'] <= pd.to_datetime('2023-05-23'))
df_pred_range = df_reset.loc[mask]
X_pred_range = df_pred_range[features]
with open('cm_model.pkl', 'rb') as f:
    loaded_model = pickle.load(f)
predictions = loaded_model.predict(X_pred_range)
# df_pred_range[['cm1_close_pred', 'cm_chg_pred']] = predictions

print("\nPredictions for d1_date between 2023-05-06 and 2023-05-23:")
# print(df_pred_range[['cm1_close_pred', 'cm_chg_pred']])
print(predictions)
