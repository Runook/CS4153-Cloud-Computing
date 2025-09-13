from __future__ import annotations

from typing import Optional, List, Annotated
from uuid import UUID, uuid4
from datetime import datetime
from pydantic import BaseModel, Field, EmailStr, HttpUrl, StringConstraints

# Organization type constraints
OrgTypeType = Annotated[str, StringConstraints(pattern=r"^[A-Za-z][A-Za-z\s]*$", min_length=2, max_length=50)]

class OrganizationBase(BaseModel):
    name: str = Field(
        ...,
        description="Organization name",
        min_length=1,
        max_length=200,
        json_schema_extra={"example": "Columbia University"}
    )
    organization_type: OrgTypeType = Field(
        ...,
        description="Type of organization (letters and spaces only, 2-50 chars)",
        json_schema_extra={"example": "University"}
    )
    description: Optional[str] = Field(
        None,
        description="Organization description",
        max_length=1000,
        json_schema_extra={"example": "Ivy League research university in New York City"}
    )
    website: Optional[HttpUrl] = Field(
        None,
        description="Organization website URL",
        json_schema_extra={"example": "https://www.columbia.edu"}
    )
    email: Optional[EmailStr] = Field(
        None,
        description="Organization contact email",
        json_schema_extra={"example": "info@columbia.edu"}
    )
    phone: Optional[str] = Field(
        None,
        description="Organization phone number in any reasonable format",
        json_schema_extra={"example": "+1-212-854-1754"}
    )
    founded_year: Optional[int] = Field(
        None,
        description="Year the organization was founded",
        ge=1000,
        le=2030,
        json_schema_extra={"example": 1754}
    )
    employee_count: Optional[int] = Field(
        None,
        description="Approximate number of employees",
        ge=0,
        json_schema_extra={"example": 25000}
    )

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "name": "Columbia University",
                    "organization_type": "University",
                    "description": "Ivy League research university in New York City",
                    "website": "https://www.columbia.edu",
                    "email": "info@columbia.edu",
                    "phone": "+1-212-854-1754",
                    "founded_year": 1754,
                    "employee_count": 25000
                }
            ]
        }
    }


class OrganizationCreate(OrganizationBase):
    """Creation payload for an Organization."""
    
    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "name": "Google Inc",
                    "organization_type": "Technology Company",
                    "description": "Multinational technology company focusing on search engine technology",
                    "website": "https://www.google.com",
                    "email": "contact@google.com",
                    "phone": "+1-650-253-0000",
                    "founded_year": 1998,
                    "employee_count": 150000
                }
            ]
        }
    }


class OrganizationUpdate(BaseModel):
    """Partial update for an Organization; supply only fields to change."""
    
    name: Optional[str] = Field(
        None, 
        description="Organization name", 
        min_length=1, 
        max_length=200,
        json_schema_extra={"example": "Google LLC"}
    )
    organization_type: Optional[OrgTypeType] = Field(
        None, 
        description="Organization type",
        json_schema_extra={"example": "Corporation"}
    )
    description: Optional[str] = Field(
        None, 
        description="Organization description",
        max_length=1000,
        json_schema_extra={"example": "Updated description"}
    )
    website: Optional[HttpUrl] = Field(
        None, 
        description="Organization website",
        json_schema_extra={"example": "https://www.example.com"}
    )
    email: Optional[EmailStr] = Field(
        None, 
        description="Organization email",
        json_schema_extra={"example": "newcontact@example.com"}
    )
    phone: Optional[str] = Field(
        None, 
        description="Organization phone",
        json_schema_extra={"example": "+1-555-123-4567"}
    )
    founded_year: Optional[int] = Field(
        None, 
        description="Founded year",
        ge=1000, 
        le=2030,
        json_schema_extra={"example": 2000}
    )
    employee_count: Optional[int] = Field(
        None, 
        description="Employee count",
        ge=0,
        json_schema_extra={"example": 50000}
    )

    model_config = {
        "json_schema_extra": {
            "examples": [
                {"name": "Google LLC", "organization_type": "Corporation"},
                {"employee_count": 180000},
                {"website": "https://www.newsite.com", "email": "new@example.com"}
            ]
        }
    }


class OrganizationRead(OrganizationBase):
    """Server representation returned to clients."""
    
    id: UUID = Field(
        default_factory=uuid4,
        description="Server-generated Organization ID",
        json_schema_extra={"example": "12345678-1234-4123-8123-123456789012"}
    )
    created_at: datetime = Field(
        default_factory=datetime.utcnow,
        description="Creation timestamp (UTC)",
        json_schema_extra={"example": "2025-01-15T10:20:30Z"}
    )
    updated_at: datetime = Field(
        default_factory=datetime.utcnow,
        description="Last update timestamp (UTC)",
        json_schema_extra={"example": "2025-01-16T12:00:00Z"}
    )

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "id": "12345678-1234-4123-8123-123456789012",
                    "name": "Columbia University",
                    "organization_type": "University",
                    "description": "Ivy League research university in New York City",
                    "website": "https://www.columbia.edu",
                    "email": "info@columbia.edu",
                    "phone": "+1-212-854-1754",
                    "founded_year": 1754,
                    "employee_count": 25000,
                    "created_at": "2025-01-15T10:20:30Z",
                    "updated_at": "2025-01-16T12:00:00Z"
                }
            ]
        }
    }
