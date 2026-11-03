import requests
# API EPLORATION AND DATA PROFILING
url = "https://himalayas.app/jobs/api"

all_jobs = []
cursor = None

for page in range(2):

    params = {"limit": 5}

    if cursor:
        params["cursor"] = cursor

    response = requests.get(
        url,
        params=params,
        timeout=30
    )

    response.raise_for_status()

    data = response.json()

    jobs = data["jobs"]

    all_jobs.extend(jobs)

    cursor = data.get("nextCursor")

    print(f"Page {page + 1}: {len(jobs)} jobs")

    if not cursor:
        break

print("---------------------")
print("Total collected:", len(all_jobs))

unique_guids = {job["guid"] for job in all_jobs}

print("Unique jobs:", len(unique_guids))

import pandas as pd

df = pd.DataFrame(all_jobs)

columns = [
    "guid",
    "title",
    "companyName",
    "employmentType",
    "seniority",
    "minSalary",
    "maxSalary",
    "currency",
    "salaryPeriod",
    "locationRestrictions",
    "pubDate",
    "applicationLink"
]

df = df[columns]

print("\nDataFrame Shape:")
print(df.shape)

print("\nFirst 5 Rows:")
print(df.head())

print("\nColumn Types:")
print(df.dtypes)

print("\nMissing Values:")
print(df.isnull().sum())


print("\nSeniority Examples:")
print(df["seniority"].head().to_list())

print("\nLocation Examples:")
print(df["locationRestrictions"].head().to_list())

print("\nSalary Information:")
print(
    df[
        ["minSalary", "maxSalary", "currency", "salaryPeriod"]
    ].head(10).to_string(index=False)
)

print("\nPublication Dates:")
print(
    pd.to_datetime(df["pubDate"], unit="s", utc=True).head()
)