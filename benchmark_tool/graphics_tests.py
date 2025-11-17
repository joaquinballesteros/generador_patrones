import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Load the data from the provided CSV file
df = pd.read_csv("benchmark_summary.csv")

# --- 1. Calculate Average Pass Rates ---

# Define the columns for the pass rates (percentages)
pass_rate_columns = ['structural_pass_rate', 'quality_pass_rate', 'behavioral_pass_rate']

# Calculate the mean of pass rates for each LLM
df_avg_pass_rates = df.groupby('llm')[pass_rate_columns].mean().reset_index()

# Define the titles and corresponding columns for the plots
plot_definitions = [
    ('Average Structural Test Pass Rate (%)', 'structural_pass_rate'),
    ('Average Quality Test Pass Rate (%)', 'quality_pass_rate'),
    ('Average Behavioral Test Pass Rate (%)', 'behavioral_pass_rate')
]

# --- 2. Generate Individual Bar Plots ---

# Create the figure and axes for the subplots (3 rows, 1 column)
fig, axes = plt.subplots(3, 1, figsize=(12, 18))
axes = axes.flatten() # Flatten the array for easy iteration

# Loop through each test type to create a separate bar plot
for i, (title, column) in enumerate(plot_definitions):
    # Select the current axis
    ax = axes[i]
    
    # Create the bar plot using seaborn
    # Sort values to visually highlight the best performers
    sns.barplot(
        x='llm', 
        y=column, 
        data=df_avg_pass_rates.sort_values(by=column, ascending=False), 
        ax=ax, 
        palette='magma'
    )
    
    # Set the title and labels for the subplot
    ax.set_title(title, fontsize=16)
    ax.set_xlabel('Language Model (LLM)', fontsize=12)
    ax.set_ylabel('Average Pass Rate (%)', fontsize=12)
    ax.grid(axis='y', linestyle='--')
    ax.set_ylim(0, 100) # Set Y-axis limit from 0 to 100 for a percentage
    
    # CORRECTED: Rotate x-axis labels using plt.setp for Axes object for rotation and alignment
    plt.setp(ax.get_xticklabels(), rotation=45, ha='right')

# Adjust layout to prevent subplots from overlapping
plt.tight_layout(rect=[0, 0, 1, 0.98]) # Adjust for a super title

# Set a super title for the entire figure
fig.suptitle('LLM Performance: Average Test Pass Rates by Test Type', fontsize=20, y=1.0)

# Save the plot
plt.savefig('individual_pass_rate_bar_plots.png')

# Show a confirmation message (the image will be displayed after execution)
print("Generated 'individual_pass_rate_bar_plots.png'")