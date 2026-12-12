
import time
import uuid
import json
import urllib.request


def start_profile(sc):
    """
    Start profiling for one notebook cell.
    Returns a unique execution ID and start time.
    """

    execution_id = uuid.uuid4().hex
    job_group_id = f"cell_{execution_id}"

    sc.setJobGroup(
        job_group_id,
        f"Notebook Cell Execution {execution_id}"
    )

    return {
        "execution_id": execution_id,
        "job_group_id": job_group_id,
        "start_time": time.time()
    }


def fetch_stage_metrics(sc, stage_ids):
    """
    Fetch detailed stage metrics from Spark UI REST API.
    """

    ui_url = sc.uiWebUrl

    if not ui_url or not stage_ids:
        return {}

    try:
        app_id = sc.applicationId

        url = (
            f"{ui_url}/api/v1/applications/"
            f"{app_id}/stages"
        )

        with urllib.request.urlopen(url, timeout=5) as response:
            stage_data = json.loads(
                response.read().decode("utf-8")
            )

        # Keep only stages belonging to this cell execution.
        selected_stages = [
            stage for stage in stage_data
            if stage.get("stageId") in stage_ids
        ]

        # Keep the latest attempt for each stage.
        latest_attempts = {}

        for stage in selected_stages:
            stage_id = stage["stageId"]

            if (
                stage_id not in latest_attempts
                or stage.get("attemptId", 0)
                > latest_attempts[stage_id].get("attemptId", 0)
            ):
                latest_attempts[stage_id] = stage

        fields = [
            "shuffleReadBytes",
            "shuffleWriteBytes",
            "memoryBytesSpilled",
            "diskBytesSpilled",
            "executorRunTime",
            "inputBytes",
            "outputBytes"
        ]

        totals = {
            field: sum(
                stage.get(field, 0) or 0
                for stage in latest_attempts.values()
            )
            for field in fields
        }

        return {
            "stage_metrics": totals,
            "stage_attempts": len(latest_attempts)
        }

    except Exception as error:
        return {
            "error": str(error)
        }


def finish_profile(sc, profile_context):
    """
    Collect Spark job, stage and performance metrics
    for one notebook cell execution.
    """

    execution_id = profile_context["execution_id"]
    job_group_id = profile_context["job_group_id"]

    execution_time = round(
        time.time() - profile_context["start_time"], 2
    )

    try:
        tracker = sc.statusTracker()

        # Get only jobs belonging to this cell execution.
        job_ids = tracker.getJobIdsForGroup(job_group_id)

        jobs = []
        stage_ids = set()

        for job_id in job_ids:
            job_info = tracker.getJobInfo(job_id)

            if job_info is None:
                continue

            current_stage_ids = list(job_info.stageIds)
            stage_ids.update(current_stage_ids)

            jobs.append({
                "job_id": job_id,
                "status": str(job_info.status),
                "stage_ids": current_stage_ids
            })

        stages = []

        for stage_id in sorted(stage_ids):
            stage_info = tracker.getStageInfo(stage_id)

            if stage_info is None:
                continue

            stages.append({
                "stage_id": stage_id,
                "name": stage_info.name,
                "total_tasks": stage_info.numTasks,
                "completed_tasks": stage_info.numCompletedTasks,
                "failed_tasks": stage_info.numFailedTasks
            })

        # Fetch detailed metrics from Spark UI.
        detailed_metrics = fetch_stage_metrics(sc, stage_ids)

        raw_metrics = detailed_metrics.get(
            "stage_metrics", {}
        )

        def to_mb(value):
            return round(value / (1024 * 1024), 2)

        performance_metrics = {
            "shuffle_read_mb": to_mb(
                raw_metrics.get("shuffleReadBytes", 0)
            ),
            "shuffle_write_mb": to_mb(
                raw_metrics.get("shuffleWriteBytes", 0)
            ),
            "memory_spill_mb": to_mb(
                raw_metrics.get("memoryBytesSpilled", 0)
            ),
            "disk_spill_mb": to_mb(
                raw_metrics.get("diskBytesSpilled", 0)
            ),
            "executor_runtime_ms": raw_metrics.get(
                "executorRunTime", 0
            ),
            "input_mb": to_mb(
                raw_metrics.get("inputBytes", 0)
            ),
            "output_mb": to_mb(
                raw_metrics.get("outputBytes", 0)
            )
        }

        return {
            "execution_id": execution_id,
            "execution_time_seconds": execution_time,
            "job_count": len(jobs),
            "stage_count": len(stages),
            "jobs": jobs,
            "stages": stages,
            "performance_metrics": performance_metrics,
            "metrics_error": detailed_metrics.get("error")
        }

    finally:
        # Clear job group properties after profiling.
        sc.setLocalProperty("spark.jobGroup.id", None)
        sc.setLocalProperty("spark.job.description", None)
        sc.setLocalProperty("spark.job.interruptOnCancel", None)
