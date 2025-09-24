## Obtaining Streetlight Access
Caltrans employees, researchers, and contractors have access to Streetlight Data, including the API. In order to gain access:

1. While connected to the Caltrans VPN or secure network, fill out the [appropriate form on Onramp](https://datadigitalservices.onramp.dot.ca.gov/big-data-geoanalytics-resource-center) depending on your relationship to Caltrans
2. Wait for access to be approved, then set up your Streetlight Account.
3. Request an API key by emailing the Big Data and Analytics Team. Currently, the appropriate contact is [Natalie Amberg](mailto:natalie.amberg@dot.ca.gov).
4. Save your API Key to a file outside of version control. Ideally, this should be done by placing it in a directory that is not inside the repository in which you are working, or by using a `.gitignore` file. It is recommended to also save the path to thie file in an environment variable, as is done in [example code](../example_code/).