from .constants import DEFAULT_WAIT_TIME_BEFORE_CALLS, TRAVEL_MODES
from .run_analysis import (
    make_analysis_requests,
    wait_for_analyses_to_complete,
    get_analysis_response,
)
import pandas as pd
import typing
import time


def run_and_wait_for_truck_network_performance(
    streetlight_key: str,
    streetlight_email: str,
    zone_set_names: typing.Iterable[str],
    analysis_names: typing.Iterable[str],
    wait_time_between_calls: int = DEFAULT_WAIT_TIME_BEFORE_CALLS,
) -> dict[str, pd.DataFrame]:
    """
    Run analyses for truck network performance, and return a list of analyses that run and their available metrics.

    Params:
    streetlight_key: A string containing your streetlight key
    streetlight_email: A string containing your streetlight email
    zone_set_names: A list of the names of zone sets that should correspond 1:1 with analysis_names.
    analysis_names: A list of the names of the desired analyses that should correspond 1:1 with zone_set_names.
    wait_time_between_calls: The time to wait between successive Streetlight API calls, defaults to 3.

    Returns:
    A dict mapping analysis names to their valid metrics.
    """
    analysis_parameters = get_truck_network_performance_params(
        zone_set_names, analysis_names
    )

    time.sleep(wait_time_between_calls)
    run_analysis_response = make_analysis_requests(
        streetlight_key,
        streetlight_email,
        analysis_parameters,
        wait_time_between_calls=wait_time_between_calls,
    )
    print(
        "The analysis requests have been made. This script will halt when they are complete, but you may use a keyboard interrupt to exit and they will continue."
    )
    time.sleep(wait_time_between_calls)
    analysis_metrics = wait_for_analyses_to_complete(
        streetlight_key, run_analysis_response
    )
    return analysis_metrics

def run_and_wait_for_all_vehicles_network_performance(
    streetlight_key: str,
    streetlight_email: str,
    zone_set_names: typing.Iterable[str],
    analysis_names: typing.Iterable[str],
    wait_time_between_calls: int = DEFAULT_WAIT_TIME_BEFORE_CALLS,
) -> dict[str, pd.DataFrame]:
    """
    Run analyses for truck network performance, and return a list of analyses that run and their available metrics.

    Params:
    streetlight_key: A string containing your streetlight key
    streetlight_email: A string containing your streetlight email
    zone_set_names: A list of the names of zone sets that should correspond 1:1 with analysis_names.
    analysis_names: A list of the names of the desired analyses that should correspond 1:1 with zone_set_names.
    wait_time_between_calls: The time to wait between successive Streetlight API calls, defaults to 3.

    Returns:
    A dict mapping analysis names to their valid metrics.
    """
    analysis_parameters = get_all_vehicles_network_performance_params(
        zone_set_names, analysis_names
    )

    time.sleep(wait_time_between_calls)
    run_analysis_response = make_analysis_requests(
        streetlight_key,
        streetlight_email,
        analysis_parameters,
        wait_time_between_calls=wait_time_between_calls,
    )
    print(
        "The analysis requests have been made. This script will halt when they are complete, but you may use a keyboard interrupt to exit and they will continue."
    )
    time.sleep(wait_time_between_calls)
    analysis_metrics = wait_for_analyses_to_complete(
        streetlight_key, run_analysis_response
    )
    return analysis_metrics


def get_truck_network_performance_params(
    zone_set_names: typing.Iterable[str], analysis_names: typing.Iterable[str]
) -> list[dict[str, object]]:
    """
    Get parameters to pass to make_analysis_requests for TTTRI calculation. These parameters do not include authentication information.

    Params:
    zone_set_names: A list of the names of zone sets that should correspond 1:1 with analysis_names.
    analysis_names: A list of the names of the desired analyses that should correspond 1:1 with zone_set_names.

    Returns:
    A dict representing parameters necessary for TTTRI calculation
    """
    network_performance_params = [
        {
            "analysis_name": analysis_name,
            "analysis_type": "Network_Performance",
            "travel_mode_type": "Truck",
            "travel_mode_data": "MEDIUM_DUTY_HEAVY_DUTY",
            "output_type": "volume",
            "date_ranges": [
                {
                    "start_date": "01/01/2023",
                    "end_date": "12/31/2023",
                }
            ],
            "day_parts": "All Day|0023",
            "day_types": "All Days|17",
            "oz_sets": [{"name": zone_set_name}],
            "unit_of_measurement": "miles",
            "metric_type": "segment",
            "enable_speed_percentile": True,
            "speed_percentile_bins": "5,50",
            "enable_visualization": True,
        }
        for zone_set_name, analysis_name in zip(zone_set_names, analysis_names)
    ]
    return network_performance_params




def get_all_vehicles_network_performance_params(
    zone_set_names: typing.Iterable[str],
    analysis_names: typing.Iterable[str],
) -> list[dict[str, object]]:
    """
    Get parameters to pass to make_analysis_requests for TTTRI calculation.
    These parameters do not include authentication information.

    Params:
    zone_set_names: A list of zone set names, should correspond 1:1 with analysis_names.
    analysis_names: A list of analysis names, should correspond 1:1 with zone_set_names.

    Returns:
    A list of dicts representing parameters for volume calculation.
    """

    network_performance_params = []

    for zone_set_name, analysis_name in zip(zone_set_names, analysis_names):
        for travel_mode in TRAVEL_MODES:
            param = {
                "analysis_name": f"{analysis_name}_{travel_mode}",
                "analysis_type": "Network_Performance",
                "travel_mode_type": travel_mode,
                "output_type": "volume",
                "date_ranges": [
                    {
                        "start_date": "01/01/2023",
                        "end_date": "12/31/2023",
                    }
                ],
                "day_parts": "All Day|0023",
                "day_types": "All Days|17",
                "oz_sets": [{"name": zone_set_name}],
                "unit_of_measurement": "miles",
                "metric_type": "segment",
                "enable_speed_percentile": False,
                "enable_visualization": True,
            }
            network_performance_params.append(param)

    return network_performance_params
