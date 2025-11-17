import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Load the data from the provided CSV file
df = pd.read_csv("benchmark_summary.csv")

# --- 2. Bar Plots for Average Code Metrics ---

# Define the columns for the code metrics
metric_columns = ['loc_code', 'average_complexity', 'max_complexity', 'max_parameters']

# Calculate the mean of metrics for each LLM
df_avg_metrics = df.groupby('llm')[metric_columns].mean().reset_index()

# Determine the number of subplots
n_metrics = len(metric_columns)
n_rows = 2
n_cols = 2

# Create the figure and axes for the subplots
fig, axes = plt.subplots(n_rows, n_cols, figsize=(18, 12))
axes = axes.flatten() # Flatten the array for easy iteration

# Loop through each metric column to create a bar plot
for i, metric in enumerate(metric_columns):
    # Select the current axis
    ax = axes[i]
    
    # Create the bar plot using seaborn
    sns.barplot(x='llm', y=metric, data=df_avg_metrics, ax=ax, palette='plasma')
    
    # Set the title and labels for the subplot
    ax.set_title(f'Average {metric.replace("_", " ").title()} by LLM', fontsize=14)
    ax.set_xlabel('Language Model (LLM)', fontsize=10)
    ax.set_ylabel(f'Average {metric.replace("_", " ").title()}', fontsize=10)
    ax.grid(axis='y', linestyle='--')
    ax.tick_params(axis='x', rotation=45) # Rotate x-axis labels

# Remove any unused subplots
for j in range(n_metrics, n_rows * n_cols):
    fig.delaxes(axes[j])

# Adjust layout to prevent subplots from overlapping
plt.tight_layout()

# Set a super title for the entire figure
fig.suptitle('Bar Plots for Average Code Metrics by LLM', fontsize=20, y=1.02)

# Save the plot
plt.savefig('average_code_metrics_bar_plots.png')

# Show a confirmation message (the image will be displayed after execution)
print("Generated 'average_code_metrics_bar_plots.png'")