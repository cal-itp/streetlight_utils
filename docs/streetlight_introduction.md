# Automated StreetLight Analyses Using the StreetLight API and streetlight_utils


## Streetlight Introduction 
Streetlight provides data about traffic volumes, speeds, and other roadway performance metrics. Analyses can be run through a [web interface](https://insight.streetlightdata.com/), which offers a visual interface for manually setting up zone sets, configuring parameters, and running analyses, perfect for small or one-off projects or using an API. For CSIS scripts, we query the API through the lightweight `streetlight_utils` package, which supports creating queries and uploading results to GCS. For more information about the Streetlight API, see their [documentation](https://developer.streetlightdata.com/docs/) For developers, StreetLight also provides an interactive API playground at [their developer site](https://developer.streetlightdata.com/reference/create-and-run-an-analysis-1) where you can test and run API analysis calls directly.


***
 

## Streetlight_utils
- We have built the `streetlight_utils` as a collection of reusable functions designed to initiate various types of analyses via the StreetLight API. This workflow enables automated, scalable execution of analyses, allowing users to submit and manage jobs programmatically and in batches. The utilities handle rate limits, API retries, and status polling to ensure smooth and reliable interactions. They also simplify retrieving and storing results, eliminating the need to manually use the web app. 
- Additionally, users can quickly switch between vehicle types and zone sets for flexible and customizable analyses. Currently, the utilities focus on supporting `Network Performance analyses`, but the modular structure makes it easy to extend and add support for other StreetLight InSight product types as needed. Below are the key components of `streetlight_utils`:



    - `constants.py` defines default settings used across the utility, including wait times between API calls, rate limit safeguards, HTTP success codes, and supported travel modes for `Network Performance analyses`. It centralizes configuration to simplify maintenance and future updates. 
    - `urls.py`stores the API endpoint URLs used throughout the utility, including those for submitting new analyses, checking job statuses, and downloading results for completed analyses.
    - `network_performance.py` provides higher-level functions specifically tailored for **Network Performance analyses**. It currently supports initiating and monitoring analyses for both **Truck** and **All Vehicles** modes using preconfigured parameters. These functions simplify batch submissions by handling authentication, zone set pairing, and status tracking. You can customize key parameters such as `streetlight_key`, `streetlight_email`, `zone_set_names`, `analysis_names`, and `wait_time_between_calls` to control authentication, analysis naming, zone selection, and API call timing within `constants.py` before running functions in this module.
    - `run_analysis.py` manages core API interactions by submitting multiple analyses with built-in rate limiting and error handling. It continuously polls the API to track analysis completion, returns available metrics once ready, and downloads results. Additionally, it supports saving these results to Google Cloud Storage, maintaining a 1:1 mapping between analysis names and output file names.

***

## Using the StreetLight Network Performance Tool
- To obtain metrics such as traffic volumes, speeds, Vehicle Miles Traveled (VMT), or congestion data from 2019 through the most recent available year (currently 2023), we use the StreetLight Network Performance Tool.
- To customize your analysis, such as modifying metrics, date ranges, travel modes, or output types, you can update or create parameter functions in network_performance.py (e.g., modifying `get_all_vehicles_network_performance_params`). For detailed customization options, refer to the [StreetLight API Guide](https://developer.streetlightdata.com/docs/intro-to-the-insight-web-api).



### Defining Zones for Metrics

- Zones are defined directly within the StreetLight platform under the Zones section [StreetLight Zones](https://insight.streetlightdata.com/zones). Create new zone sets and add the road segments relevant to your analysis.  Eg: For ZEV metrics we define zones by selecting the road segments (ideally primary road) nearest to charger locations. Different analyses may have different requirements, but for `Network Performance analyses`, the `"Road Classification"` options should be configured to exclude `"Service"` and `"Unclassified"` roads. Additionally, the `"Split Segment Length By"` option should be set to `"Residential Intersections"`



### Setting Up the API
- After defining zones and updating your analysis parameters in network_performance.py, obtain your StreetLight API key and save it in a file named `STREETLIGHT_KEY` located in `csis-metrics/project_prioritization/metrics/`. This file should contain only the API key. For implementation details, see the [Proof of Concept PR](https://github.com/cal-itp/csis-metrics/pull/190).
- An example notebook to initiate StreetLight analyses is provided in the metrics folder. In the second cell of `streetlight_initiate.ipynb`, set your StreetLight user email as an environment variable.
- In the third cell of the notebook, define your project names along with their corresponding zone sets. Ensure that each project name is unique to avoid conflicts during analysis execution.


### Running the Analyses
- Run the `streetlight_initiate.ipynb` notebook to initiate analyses for your desired vehicle types (e.g., “all vehicles” and “truck” volumes) using the Network Performance Tool.
- Example Code:
```
streetlight_utils.run_and_wait_for_all_vehicles_network_performance(
    streetlight_key=streetlight_key,
    streetlight_email=os.getenv("STREETLIGHT_EMAIL"),
    zone_set_names=project_names_to_zone_set.values(),
    analysis_names=project_names_to_zone_set.keys(),
)
```

- The notebook will trigger the analysis jobs on StreetLight’s platform. After initiation, you can safely stop the notebook, it does not need to remain running for analyses to complete.
- Track the progress and status of your analyses directly in the StreetLight Analyses Platform.


### Export and Process Results
- After analyses are complete, create a mapping of project analysis names to their respective output file names and specify the `Google Cloud Storage folder` path for saving the results.
- Use the `save_analysis_response_to_gcs` function from `streetlight_utils`, supplying your StreetLight API key, GCS path, desired metrics, analysis names, and output file names to export and save the results as CSV files. For implementation examples, see Cell 4 in the `zev_aadt_testing.ipynb` notebook.
- One important note is that the `desired_metrics` parameter varies depending on the specific StreetLight tool being used. For example, when running a `Network Performance analysis`, you would specify `"network_performance_seg_metrics"` as the desired metrics. These metric identifiers can be found in the filenames of analysis result files downloaded from the StreetLight web platform. For instance, a file might be named `"1958923_ZEV_AADT_Truck_Sample_Analysis_network_performance_seg_metrics.csv"`, where the portion `"network_performance_seg_metrics"` indicates the appropriate value to use for the desired_metrics parameter.

