# Automated StreetLight Analyses Using the StreetLight API and streetlight_utils


## Streetlight Introduction 
Streetlight provides data about traffic volumes, speeds, and other roadway performance metrics. Analyses can be run through a [web interface](https://insight.streetlightdata.com/), which offers a visual interface for manually setting up zone sets, configuring parameters, and running analyses, perfect for small or one-off projects or using an API. For CSIS scripts, we query the API through the lightweight `streetlight_utils` package, which supports creating queries and uploading results to GCS. For more information about the Streetlight API, see their [documentation](https://developer.streetlightdata.com/docs/) For developers, StreetLight also provides an interactive API playground at [their developer site](https://developer.streetlightdata.com/reference/create-and-run-an-analysis-1) where you can test and run API analysis calls directly.


***
 

## Streetlight_utils
- We have built the `streetlight_utils` as a collection of reusable functions designed to initiate various types of analyses via the StreetLight API. This workflow enables automated, scalable execution of analyses, allowing users to submit and manage jobs programmatically and in batches. The utilities reduce the need to run analyses manually using the web app, improving reproducibility and reducing manual work when running batches of analyses.
- Additionally, users can quickly switch between vehicle types and zone sets for flexible and customizable analyses. Currently, the utilities focus on supporting `Network Performance analyses`, but the modular structure makes it easy to extend and add support for other StreetLight InSight product types as needed. Below are the key components of `streetlight_utils`:



    - `constants.py` defines default settings used across the utility, including wait times between API calls, rate limit safeguards, HTTP success codes, and supported travel modes for `Network Performance analyses`. It centralizes configuration to simplify maintenance and future updates. 
    - `urls.py`stores the API endpoint URLs used throughout the utility, including those for submitting new analyses, checking job statuses, and downloading results for completed analyses.
    - `network_performance.py` provides higher-level functions specifically tailored for **Network Performance analyses**. It currently supports initiating and monitoring analyses for both **Truck** and **All Vehicles** modes using preconfigured parameters. These functions simplify batch submissions by handling authentication, zone set pairing, and status tracking. You can customize key parameters such as `streetlight_key`, `streetlight_email`, `zone_set_names`, `analysis_names`, and `wait_time_between_calls` to control authentication, analysis naming, zone selection, and API call timing within `constants.py` before running functions in this module.
    - `run_analysis.py` manages core API interactions by submitting multiple analyses with built-in rate limiting and error handling. It continuously polls the API to track analysis completion, returns available metrics once ready, and downloads results. Additionally, it supports saving these results to Google Cloud Storage, maintaining a 1:1 mapping between analysis names and output file names.

***

## Usage Example: Using the StreetLight Network Performance Tool
- To obtain metrics such as traffic volumes, speeds, Vehicle Miles Traveled (VMT), or congestion data, we use the StreetLight Network Performance Tool. This tool provides metrics over a flexible set of corridors, and is associated with the newest data, especially for trucks.
- To customize your analysis, such as modifying metrics, date ranges, travel modes, or output types, you can update or create parameter functions in network_performance.py (e.g., modifying `get_all_vehicles_network_performance_params`). For detailed customization options, refer to the [StreetLight API Guide](https://developer.streetlightdata.com/docs/intro-to-the-insight-web-api).



### Defining Zones for Metrics

- Zones are defined directly within the StreetLight platform under the Zones section [StreetLight Zones](https://insight.streetlightdata.com/zones). Create new zone sets and add the road segments relevant to your analysis.  Eg: For ZEV metric exploration, we define zones by selecting the road segments (ideally primary road) nearest to charger locations. Different analyses may have different requirements, but for `Network Performance analyses`, the `"Road Classification"` options should be configured to exclude `"Service"` and `"Unclassified"` roads. Additionally, the `"Split Segment Length By"` option should be set to `"Residential Intersections"`. If this is not set correctly for all segments, Streetlight may skip segments in the output without warning.



### Authenticating to the API
- Obtain an API key and store it outside version control following the [API Key Instructions](./dot_api_access.md)
- Most functions require either / both of your Streetlight API key and the email associated with your Streetlight account. In the example code, we use a dotenv file to store this.


### Running the Analyses
- Use the functions in `run_analysis.py` to initiate an analysis. 
- Example Code:

```
streetlight_utils.run_and_wait_for_all_vehicles_network_performance(
    streetlight_key=streetlight_key,
    streetlight_email=os.getenv("STREETLIGHT_EMAIL"),
    zone_set_names=project_names_to_zone_set.values(),
    analysis_names=project_names_to_zone_set.keys(),
)
```

- These functions will trigger the analysis jobs on StreetLight’s platform. After initiation, you can safely stop the notebook, it does not need to remain running for analyses to complete.
- Track the progress and status of your analyses directly in the StreetLight Analyses Platform.


### Export and Process Results
- After analyses are complete, you can download the analysis and save it locally, to GCS, or to another file.
- Example Code:

```
response = streetlight_utils.get_analysis_response(
    streetlight_key=streetlight_key,
    metric=target_analysis_metric,
    name=target_analysis_name
)
response.to_csv(f"./example_output/{target_analysis_name}.csv")
```