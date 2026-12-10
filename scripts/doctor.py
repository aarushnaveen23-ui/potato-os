import json
from services.health_check import run_diagnostics

def main():
    report=run_diagnostics()
    print(json.dumps(report,indent=2))
    return 0 if report["all_modules_found"] else 1

if __name__=="__main__": raise SystemExit(main())
