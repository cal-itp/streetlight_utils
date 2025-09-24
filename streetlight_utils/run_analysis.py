from .constants import (
    DEFAULT_WAIT_TIME_BEFORE_CALLS,
    RESPONSE_SUCCESS_CODES,
    MAX_NEW_ANALYSIS_CALLS_PER_MINUTE,
)
from .urls import (
    NEW_ANALYSIS_URL,
    STATUS_URL,
    STREETLIGHT_METRICS_URL,
)
import requests
import pandas as pd
import time


def _attempt_individual_new_analysis_api_call(
    streetlight_key: str, streetlight_email: str, parameters: dict[str, object]
) -> dict[str, object] | None:
    """
    Make a "new analysis" API call using the specified authentication and parameters.
    """
    payload = dict(parameters)
    payload["insight_login_email"] = streetlight_email
    headers = {"accept": "application/json", "content-type": "application/json"}
    url_params = {"key": streetlight_key}
    try:
        response = requests.post(
            NEW_ANALYSIS_URL, headers=headers, json=payload, params=url_params
        )
    except requests.exceptions.ConnectionError as e:
        print(f"Got error on making the API call: {e}")
        return None
    try:
        data = response.json()
    except requests.exceptions.JSONDecodeError:
        print(f"Did not receive valid JSON. Received text instead: {response.text}")
        return None
    data["_status_code"] = response.status_code
    return data


def make_analysis_requests(
    streetlight_key: str,
    streetlight_email: str,
    parameters: list[dict[str, object]],
    wait_time_between_calls: int = DEFAULT_WAIT_TIME_BEFORE_CALLS,
    max_calls_per_minute: int = MAX_NEW_ANALYSIS_CALLS_PER_MINUTE,
) -> list[dict[str, object]]:
    """
    Make analysis requests for each element of a list of parameters.
    Returns a list of responses from the request, with _status_code indicating the status.
    Prints any non 200/201 responses received, since these indicate an error.
    
    Params:
    streetlight_key: A Streetlight API key.
    streetlight_email: The email to attribute the new analysis to. Must be associated with a Streetlight Insight account
    parameters: The parameters to use for the request. Documented at https://developer.streetlightdata.com/reference/create-and-run-an-analysis-1
    wait_time_between_calls: The amount of time to wait between API calls, defaults to 3
    max_calls_per_minute: The number of API calls allowed per minute, defaults to 9
    
    Returns:
    The response from the Streetlight Insight API as a dict, with an additional field _status_code.
    The API response is documented at https://developer.streetlightdata.com/reference/create-and-run-an-analysis-1.
    """
    print(f"Preparing to make {len(parameters)} Streetlight New Analysis requests")
    output = []
    start_time = time.time()
    call_times_within_one_minute = []
    # Iterate through each set of parameters
    for parameter_set in parameters:
        # Avoid making too many calls per minute
        # This is pretty crude, we might want to improve it later
        if len(call_times_within_one_minute) >= max_calls_per_minute:
            print("Waiting to avoid API limits")
        while len(call_times_within_one_minute) >= max_calls_per_minute:
            current_time = time.time()
            time_one_minute_ago = current_time - 60
            call_times_within_one_minute = list(
                [
                    call_time
                    for call_time in call_times_within_one_minute
                    if call_time >= time_one_minute_ago
                ]
            )
            time.sleep(0.5)
            
        # Make an API call
        data = _attempt_individual_new_analysis_api_call(
            streetlight_key, streetlight_email, parameter_set
        )
        call_times_within_one_minute.append(time.time())
        if data is not None:
            output.append(data)
        if data["_status_code"] not in RESPONSE_SUCCESS_CODES:
            print(
                f"Analysis {parameter_set['analysis_name']} returned the following error:"
            )
            print(data)
        # Sleep to avoid rate limits
        time.sleep(wait_time_between_calls)
    return output


def _attempt_new_analysis_status_request(
    streetlight_key: str, names: list[str]
) -> list[dict[str, object]]:
    """
    Create an "analysis status" request for the provided list of analysis names,
    and return the raw result with _status_code indicating the status.
    Fail gracefully if the call returns an error.
    """
    payload = {
        "analyses": [{"name": analysis_name} for analysis_name in names],
    }
    headers = {"accept": "application/json", "content-type": "application/json"}
    url_params = {"key": streetlight_key}

    try:
        response = requests.post(
            STATUS_URL, json=payload, headers=headers, params=url_params
        )
    except requests.exceptions.ConnectionError as e:
        print(f"Got error on making the API call: {e}")
        return None
    try:
        data = response.json()
    except requests.exceptions.JSONDecodeError:
        print("Did not receive JSON:")
        print(data.text)
        return None

    data["_status_code"] = response.status_code

    return data


def wait_for_analyses_to_complete(
    streetlight_key: str,
    analysis_responses: list[dict[str, object]],
    success_repeat_time: int = 10,
    error_repeat_time: int = 20,
) -> dict[str, str]:
    """
    Repeatedly make analysis status requests at a defined interval until all provided analysis responses are complete.
    Print the status of each request.
    Returns a dict mapping analysis names to their available metric tables.

    Params:
    streetlight_key: A streetlight api key
    analysis_responses: The responses from make_analysis_requests. Should be a dict with a key "name"
    success_repeat_time: The amount of time to wait before repeating an api call if it succeeds (responds with a valid status), defaults to 10
    error_repeat_time: The amount of time to wait before repeating an API call, defaults to 20
    
    Returns:
    A dict mapping analysis names to available metric tables.
    """

    successful_analysis_responses = [
        analysis_response
        for analysis_response in analysis_responses
        if analysis_response["_status_code"] in RESPONSE_SUCCESS_CODES
    ]

    saved_analysis_status = {
        analysis_response["name"]: None
        for analysis_response in successful_analysis_responses
    }
    saved_analysis_metrics = dict(saved_analysis_status)
    # move to constants
    ANALYSIS_COMPLETE = ["Available"]
    ANALYSIS_IGNORED = ["Deleted", "Cancelled"]
    while any(
        [status not in ANALYSIS_COMPLETE for status in saved_analysis_status.values()]
    ):
        incomplete_analysis_names = [
            analysis_name
            for analysis_name in saved_analysis_status.keys()
            if saved_analysis_status[analysis_name] not in ANALYSIS_COMPLETE
        ]
        analysis_status_data = _attempt_new_analysis_status_request(
            streetlight_key, incomplete_analysis_names
        )
        if analysis_status_data["_status_code"] in RESPONSE_SUCCESS_CODES:
            analysis_status_data_filtered = [
                analysis_status_datum
                for analysis_status_datum in analysis_status_data["analyses"]
                if analysis_status_datum["status"] not in ANALYSIS_IGNORED
            ]
            for analysis in analysis_status_data_filtered:
                saved_analysis_status[analysis["name"]] = analysis["status"]
                if analysis["status"] in ANALYSIS_COMPLETE:
                    saved_analysis_metrics[analysis["name"]] = analysis["metrics"]
            time.sleep(success_repeat_time)
        else:
            print("Response Error:")
            print(response.text)
            time.sleep(error_repeat_time)
        print("Current Response Status:")
        print(saved_analysis_status)

    print("All analyses are complete")
    return saved_analysis_metrics


def get_analysis_response(streetlight_key: str, metric: str, name: str):
    """
    Get a DataFrame for the specified analysis metric and name
    """
    headers = {"accept": "text/csv"}
    url = f"{STREETLIGHT_METRICS_URL}{name}/{metric}?key={streetlight_key}"
    try:
        with requests.get(url, headers=headers, stream=True) as response:
            return pd.read_csv(response.raw)
    except UnicodeDecodeError:
        response = requests.get(url, headers=headers)
        print("WARN: Pandas could not read:")
        print(response.text)
        return None


def save_analysis_response_to_gcs(
    streetlight_key: str,
    gcs_parent: str,
    desired_metrics: str,
    analysis_names: list[str],
    output_file_names: list[str],
    wait_time_between_calls: int = DEFAULT_WAIT_TIME_BEFORE_CALLS,
) -> dict[str, str | None]:
    """
    Save a list of analysis names to a specified list of output files on GCS

    Params:
    streetlight_key: A Streetlight API key.
    gcs_parent: A GCS URI where the files should be saved. This must lead to an existing bucket or a folder within the bucket, a new folder will not be created. Must end with a "/".
    desired_metrics: The metrics definition that will be saved. Must be the same for each analysis. Use wait_for_analyses_to_complete to get a complete list of metrics that are valid for any given analysis.
    analysis_names: A list of the names of the desired analyses that should correspond 1:1 with output_file_names.
    output_file_names: A list of the desired output file names that should correspond 1:1 with analysis_names. Each output file will be saved to gcs_parent.
    wait_time_between_calls: The time to wait between analysis calls, defaults to constants.DEFAULT_WAIT_TIME_BEFORE_CALLS. See https://developer.streetlightdata.com/docs/rate-limits

    Returns:
    A dictionary mapping values of analysis_names to the saved file name, if a valid response was returned, or None, if a valid response was not returned.
    """
    assert len(analysis_names) == len(
        output_file_names
    ), "analysis_names is not the same length as output_file_names, so a 1:1 relationship cannot be established"
    assert gcs_parent[-1] == "/", 'gcs_parent must end with "/"'
    file_names = {}
    for analysis_name, output_file_name in zip(analysis_names, output_file_names):
        time.sleep(wait_time_between_calls)
        response_df = get_analysis_response(
            streetlight_key, desired_metrics, analysis_name
        )
        if response_df is not None and response_df.index.size > 0:
            output_file_name = output_file_name
            output_gcs_uri = f"{gcs_parent}{output_file_name}"
            response_df.to_csv(output_gcs_uri)
            file_names[analysis_name] = output_file_name
        else:
            file_names[analysis_name] = None
    return file_names
