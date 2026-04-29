from enum import Enum


class DecisionRoute(str, Enum):
    AUTO_APPROVE = "auto_approve"
    HITL_REVIEW = "hitl_review"
    REJECTED = "rejected"


class ValidationStatus(str, Enum):
    SUCCESS = "success"
    FAILURE = "failure"