from db import db
from models import ProfileRequest
from profiler.postgres_profiler import profile_table
from utils.json_safe import json_safe

def run_profile_job(*args):
    """
    Run a profiling job.

    Accepts:
      - run_profile_job(request_id)
      - run_profile_job(app, request_id)
    """
    if len(args) == 1:
        request_id = args[0]
        from flask import current_app as app_obj
    else:
        app_obj, request_id = args

    with app_obj.app_context():
        record = ProfileRequest.query.get(request_id)
        if not record:
            return

        record.status = "running"
        db.session.commit()

        try:
            payload = record.request_payload
            ds = payload["data_source"]
            tables = payload["tables"]

            table_profiles = [
                profile_table(ds, table)
                for table in tables
            ]
            record.result = json_safe({
                "tables": table_profiles,
                "ai_summary": "AI enrichment stub"
            })
            record.status = "completed"

        except Exception as e:
            record.status = "failed"
            record.error = {"message": str(e)}

        db.session.commit()