
import json

from ecowatch.tools import get_ecological_risk_summary

result = get_ecological_risk_summary()

print("\n===== ECOWATCH ECOLOGICAL RISK SUMMARY =====")
print(json.dumps(result, indent=4))
