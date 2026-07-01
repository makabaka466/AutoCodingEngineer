from app.modules.commit_message_builder.service import CommitMessageBuilderService


def test_commit_message_builder_generates_fix_message_for_bug_fix() -> None:
    plan = CommitMessageBuilderService().build(
        task_description="Fix upload service transaction bug",
        changed_files=["src/upload_service.py"],
        tests_passed=True,
    )

    assert plan.blocked is False
    assert plan.message.startswith("fix:")


def test_commit_message_builder_blocks_commit_when_tests_failed() -> None:
    plan = CommitMessageBuilderService().build(
        task_description="Fix upload service transaction bug",
        changed_files=["src/upload_service.py"],
        tests_passed=False,
    )

    assert plan.blocked is True
    assert plan.blocked_reasons
