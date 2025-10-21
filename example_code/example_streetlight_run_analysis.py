import dotenv
import os
import streetlight_utils

# Get environment variables
dotenv.load_dotenv("example_dotenv")

# Get streetlight authentication info
with open(os.getenv("STREETLIGHT_KEY_PATH")) as f:
    streetlight_key = f.read()
streetlight_email = os.getenv("STREETLIGHT_EMAIL")

# Define projects to run
project_names_to_zone_set = {
    "EXAMPLE CODE ANALYSIS": "I-15/SR-74 Interchange Improvements",
}


# Run analysis (will take a while)
print("About to run analysis")
response = streetlight_utils.run_and_wait_for_all_vehicles_network_performance(
    streetlight_key=streetlight_key,
    streetlight_email=streetlight_email,
    zone_set_names=project_names_to_zone_set.values(),
    analysis_names=project_names_to_zone_set.keys(),
)

print("Analysis Complete")
print(response)