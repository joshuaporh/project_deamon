'''
Created on Aug 16, 2025

@author: etherealmech
'''
import seaborn as sns
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np

# Load sample data
tips = sns.load_dataset('tips')
iris = sns.load_dataset('iris')

# 1. Scatter plot with regression line
plt.figure(figsize=(10, 6))
sns.scatterplot(data=tips, x='total_bill', y='tip', hue='day')
plt.title('Tips vs Total Bill by Day')
plt.show()

# 2. Box plot for categorical comparison
plt.figure(figsize=(8, 6))
sns.boxplot(data=tips, x='day', y='total_bill')
plt.title('Total Bill Distribution by Day')
plt.show()

# 3. Correlation heatmap
plt.figure(figsize=(8, 6))
correlation_matrix = tips.select_dtypes(include=[np.number]).corr()
sns.heatmap(correlation_matrix, annot=True, cmap='coolwarm', center=0)
plt.title('Correlation Heatmap')
plt.show()

# 4. Distribution plot
plt.figure(figsize=(10, 4))
plt.subplot(1, 2, 1)
sns.histplot(data=tips, x='total_bill', bins=20)
plt.title('Total Bill Distribution')

plt.subplot(1, 2, 2)
sns.histplot(data=tips, x='total_bill', hue='time', multiple='stack')
plt.title('Total Bill by Time of Day')
plt.tight_layout()
plt.show()

# 5. Pair plot for multiple variables
sns.pairplot(iris, hue='species', diag_kind='hist')
plt.suptitle('Iris Dataset Pair Plot', y=1.02)
plt.show()

# 6. Violin plot
plt.figure(figsize=(8, 6))
sns.violinplot(data=tips, x='day', y='tip')
plt.title('Tip Distribution by Day')
plt.show()

# 7. Regression plot with confidence interval
plt.figure(figsize=(8, 6))
sns.regplot(data=tips, x='total_bill', y='tip')
plt.title('Tip vs Total Bill with Regression Line')
plt.show()

# 8. Count plot for categorical data
plt.figure(figsize=(8, 6))
sns.countplot(data=tips, x='day', hue='sex')
plt.title('Customer Count by Day and Gender')
plt.show()

# 9. Faceted plot (subplots)
g = sns.FacetGrid(tips, col='time', hue='sex', height=4)
g.map(sns.scatterplot, 'total_bill', 'tip')
g.add_legend()
plt.show()

# 10. Creating custom data and advanced styling
np.random.seed(42)
data = pd.DataFrame({
    'x': np.random.randn(100),
    'y': np.random.randn(100),
    'category': np.random.choice(['A', 'B', 'C'], 100)
})

plt.figure(figsize=(8, 6))
sns.set_style("whitegrid")
sns.scatterplot(data=data, x='x', y='y', hue='category', s=100, alpha=0.7)
plt.title('Custom Data Scatter Plot')
plt.show()