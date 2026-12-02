from pydantic import BaseModel, ConfigDict, model_validator

class ORMResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

class NonNullPatch(BaseModel):
    @model_validator(mode="before")
    @classmethod
    def reject_null(cls, value):
        if isinstance(value, dict) and any(v is None for k, v in value.items() if k in cls.model_fields):
            raise ValueError("Update fields cannot be null; omit fields to leave them unchanged")
        return value


def strip_text(value):
    """Trim surrounding whitespace so '   ' cannot pass min_length checks."""
    if isinstance(value, str):
        return value.strip()
    return value
