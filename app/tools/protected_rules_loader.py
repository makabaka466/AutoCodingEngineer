"""Protected rules loading helpers."""

from fnmatch import fnmatch
from pathlib import Path

import yaml
from pydantic import BaseModel, Field


class ProtectedRule(BaseModel):
    """A rule describing protected logic or files."""

    name: str
    description: str
    level: str = "normal"
    patterns: list[str] = Field(default_factory=list)
    keywords: list[str] = Field(default_factory=list)
    dangerous_keywords: list[str] = Field(default_factory=list)


DEFAULT_PROTECTED_RULES = [
    ProtectedRule(
        name="接口兼容性保护",
        level="normal",
        description="不得随意修改接口入参字段、返回结构和路由地址",
        patterns=[
            "**/*controller.py",
            "**/*controller.cs",
            "controllers/**/*.py",
            "controllers/**/*.cs",
        ],
        keywords=["controller", "route", "api"],
    ),
    ProtectedRule(
        name="生产配置保护",
        level="high",
        description="生产配置文件高风险，默认禁止自动修改",
        patterns=["appsettings.production.json", "**/web.config"],
        keywords=["appsettings.production", "connectionstrings"],
    ),
    ProtectedRule(
        name="密钥文件保护",
        level="blocked",
        description="密钥文件禁止自动修改",
        patterns=[".env", "*.pem", "*.key", "*.pfx"],
        keywords=["secret", "private key"],
    ),
]


def load_protected_rules(path: Path) -> list[ProtectedRule]:
    """Load protected rules from YAML, falling back to defaults safely."""
    if not path.exists():
        return DEFAULT_PROTECTED_RULES

    try:
        content = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        raw_rules = content.get("protected_rules", [])
        rules = [ProtectedRule.model_validate(raw_rule) for raw_rule in raw_rules]
        return rules or DEFAULT_PROTECTED_RULES
    except Exception:
        return DEFAULT_PROTECTED_RULES


def match_protected_rules(
    file_path: str,
    file_text: str,
    rules: list[ProtectedRule],
) -> list[ProtectedRule]:
    """Return the rules matched by a file path or text."""
    normalized_path = file_path.replace("\\", "/").lower()
    lowered_text = file_text.lower()
    matched: list[ProtectedRule] = []
    for rule in rules:
        pattern_hit = any(
            fnmatch(normalized_path, pattern.lower().replace("\\", "/"))
            for pattern in rule.patterns
        )
        keyword_hit = any(
            keyword.lower() in normalized_path or keyword.lower() in lowered_text
            for keyword in rule.keywords
        )
        danger_hit = any(keyword.lower() in lowered_text for keyword in rule.dangerous_keywords)
        if pattern_hit or keyword_hit or danger_hit:
            matched.append(rule)
    return matched
