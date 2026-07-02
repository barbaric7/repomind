from app.index.call_index import CallIndex
from app.services.analysis_service import AnalysisService

analysis = AnalysisService.get_analysis(
    "flask"
)

calls = CallIndex.resolve(
    analysis
)

resolved = 0

for item in calls:

    if item["targets"]:
        resolved += 1

print("Calls:", len(calls))
print("Resolved:", resolved)

print()

for item in calls[:10]:

    print(item["call"].callee)

    for target in item["targets"]:
        print(" ->", target.file_path)