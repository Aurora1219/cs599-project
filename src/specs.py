from dataclasses import dataclass, field
from typing import List


@dataclass
class ProductSpec:
    goal: str
    users: List[str]
    scenarios: List[str]
    success_metrics: List[str]


@dataclass
class ArchitectureSpec:
    modules: List[str] = field(default_factory=list)
    core_capabilities: List[str] = field(default_factory=list)


@dataclass
class ApiSpec:
    tools: List[str] = field(default_factory=list)
    events: List[str] = field(default_factory=list)
