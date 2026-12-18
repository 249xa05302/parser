# ParseKit
Extract the ZIP. On Windows double-click Start.bat or run py app.py.
Keep the terminal open. If the browser does not open, copy the printed URL.
Stop with Ctrl+C. Requires Python 3.10+ and Pydantic 2.
If needed run py -m pip install -r requirements.txt
Run tests with py -m unittest

Enter one English report and click Parse report. Copy or download the JSON.
POST /parse accepts {"text":"app crashes on Android"} and GET /schema returns the output schema.
The server listens on loopback only. No external services or stored reports.
Keyword rules choose the first matching label per field. Unknowns use null, unknown or other.
Negation, typos and multiple issues can lead to incorrect labels. Review before use.
# parser
