import dotenv
import os
import streetlight_utils

# Get environment variables
dotenv.load_dotenv("example_dotenv")

# Get streetlight authentication info
with open(os.getenv("STREETLIGHT_KEY_PATH")) as f:
    streetlight_key = f.read()

# Define target metric table from Streetlight
target_analysis_metric = "network_performance_seg_metrics"
# Define target analysis name from Streetlight - should match the name of an analysis initiated using the API
target_analysis_name = "your name here"

print("Ready to save files")

# Get analysis
response = streetlight_utils.get_analysis_response(
    streetlight_key=streetlight_key,
    metric=target_analysis_metric,
    name=target_analysis_name
)
response.to_csv(f"./example_output/{target_analysis_name}.csv")
print("Saved files")