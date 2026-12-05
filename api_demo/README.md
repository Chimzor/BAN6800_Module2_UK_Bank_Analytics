# Module 4 API demo

This demo starts the bundled FastAPI validation service, calls `/health` and `/predict` with a fictional example, prints the response, and shuts the service down. The example has marketing consent set to `false`.

The service is the Module 4 high-value probe. Its model is withheld; the response must show `decision_use: prohibited` and `human_approval_required: true`. The score is not a churn probability and must not guide customer decisions.

## Run

From the submission folder:

```bash
python -m pip install -r api_demo/service/requirements.txt
python api_demo/run_demo.py
```

The API listens only on `127.0.0.1` during the demo. Do not expose this validation service to the public internet.
