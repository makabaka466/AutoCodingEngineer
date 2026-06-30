import json

from app.tools.analysis_result_loader import load_analysis_pipeline_result


def test_analysis_result_loader_reads_prior_json(
    tmp_path,
    sample_task,
    sample_summary,
    sample_analysis,
    sample_scope,
):
    json_path = tmp_path / "analysis.json"
    payload = {
        "task": {
            "description": "修复上传接口中 IOT 表成功但 testMod 表缺失的问题",
            "project_path": "E:/demo",
            "focus_files": [],
            "focus_modules": [],
            "focus_tables": [],
            "focus_apis": [],
            "error_logs": [],
        },
        "project_summary": {
            "root_path": "E:/demo",
            "project_type": "python",
            "total_files": 1,
            "key_directories": [],
            "key_files": [],
            "detected_languages": ["python"],
            "structure_summary": "src/upload_service.py",
            "ignored_paths": [],
        },
        "analysis": {
            "task_type": "bug_fix",
            "task_type_reason": "demo",
            "task_summary": "demo",
            "related_files": [],
            "possible_root_causes": [],
            "solution_plan": [],
            "required_resources": [],
            "risk_level": "medium",
            "risk_reasons": [],
            "uncertainties": [],
        },
        "scope_control": {
            "affected_scope": [],
            "allowed_changes": [],
            "forbidden_changes": [],
            "protected_logic": [],
            "compatibility_requirements": [],
            "test_suggestions": [],
            "regression_test_suggestions": [],
        },
        "report_paths": {
            "json_path": "outputs/json/demo.json",
            "markdown_path": "outputs/reports/demo.md",
        },
    }
    json_path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    result = load_analysis_pipeline_result(json_path)

    assert result.analysis.task_type == "bug_fix"
