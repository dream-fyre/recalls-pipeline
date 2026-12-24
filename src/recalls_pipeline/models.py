"""Phase 1 — Validate and clean each record with pydantic."""
from datetime import date, datetime

from pydantic import BaseModel, field_validator, model_validator


class Recall(BaseModel):
    #Required
    recall_number: str
    event_id: str
    status: str
    classification: str
    recalling_firm: str
    recall_initiation_date: date
    report_date: date

    # Optional
    product_description: str | None = None
    reason_for_recall: str | None = None
    code_info: str | None = None
    voluntary_mandated: str | None = None
    distribution_pattern: str | None = None

    @field_validator("*", mode="before")
    @classmethod
    def empty_to_none(cls, value):
        """Treat empty strings as missing."""
        if value == "":
            return None
        return value

    @field_validator("recall_initiation_date", "report_date", mode="before")
    @classmethod
    def parse_yyyymmdd(cls, value):
        """openFDA sends dates as 'YYYYMMDD' strings."""
        if isinstance(value, str):
            return datetime.strptime(value, "%Y%m%d").date()
        return value

    @model_validator(mode="after")
    def require_product_identifier(self):
        """A recall must identify the product: description or code_info."""
        if not self.product_description and not self.code_info:
            raise ValueError("no product identifier (product_description and code_info both empty)")
        return self
