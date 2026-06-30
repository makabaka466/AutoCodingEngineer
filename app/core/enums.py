"""Application enums."""

from enum import StrEnum


class RiskLevel(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class TaskType(StrEnum):
    BUG_FIX = "bug_fix"
    NEW_FEATURE = "new_feature"
    REFACTOR = "refactor"
    SQL_CHANGE = "sql_change"
    API_CHANGE = "api_change"
    CONFIG_CHANGE = "config_change"
    DOCUMENT_TASK = "document_task"
    UNKNOWN = "unknown"
