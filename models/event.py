from __future__ import annotations

from typing import Optional, List, Annotated
from uuid import UUID, uuid4
from datetime import datetime, date
from pydantic import BaseModel, Field, validator, StringConstraints
from enum import Enum

# Event category constraints
EventCategoryType = Annotated[str, StringConstraints(pattern=r"^[A-Za-z][A-Za-z\s]*$", min_length=2, max_length=30)]

class EventStatus(str, Enum):
    """Event status enumeration."""
    PLANNED = "planned"
    ACTIVE = "active" 
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    POSTPONED = "postponed"

class EventPriority(str, Enum):
    """Event priority levels."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class EventBase(BaseModel):
    title: str = Field(
        ...,
        description="Event title",
        min_length=1,
        max_length=200,
        json_schema_extra={"example": "CS4153 Microservices Lecture"}
    )
    description: Optional[str] = Field(
        None,
        description="Detailed event description",
        max_length=2000,
        json_schema_extra={"example": "Introduction to microservices architecture and design patterns"}
    )
    category: EventCategoryType = Field(
        ...,
        description="Event category (letters and spaces only, 2-30 chars)",
        json_schema_extra={"example": "Academic"}
    )
    start_date: datetime = Field(
        ...,
        description="Event start date and time (UTC)",
        json_schema_extra={"example": "2025-09-14T14:00:00Z"}
    )
    end_date: Optional[datetime] = Field(
        None,
        description="Event end date and time (UTC)",
        json_schema_extra={"example": "2025-09-14T15:30:00Z"}
    )
    location: Optional[str] = Field(
        None,
        description="Event location or venue",
        max_length=300,
        json_schema_extra={"example": "Hamilton Hall Room 517, Columbia University"}
    )
    virtual_link: Optional[str] = Field(
        None,
        description="Virtual meeting link if applicable",
        json_schema_extra={"example": "https://zoom.us/j/123456789"}
    )
    status: EventStatus = Field(
        default=EventStatus.PLANNED,
        description="Current event status"
    )
    priority: EventPriority = Field(
        default=EventPriority.MEDIUM,
        description="Event priority level"
    )
    max_attendees: Optional[int] = Field(
        None,
        description="Maximum number of attendees (if applicable)",
        ge=1,
        le=10000,
        json_schema_extra={"example": 150}
    )
    organizer_email: Optional[str] = Field(
        None,
        description="Email of the event organizer",
        json_schema_extra={"example": "professor@columbia.edu"}
    )
    tags: List[str] = Field(
        default_factory=list,
        description="Event tags for categorization",
        json_schema_extra={"example": ["computer-science", "education", "microservices"]}
    )

    @validator('end_date')
    def validate_end_date(cls, v, values):
        """Ensure end_date is after start_date if provided."""
        if v is not None and 'start_date' in values and values['start_date'] is not None:
            if v <= values['start_date']:
                raise ValueError('End date must be after start date')
        return v

    @validator('tags')
    def validate_tags(cls, v):
        """Validate that tags are reasonable."""
        if len(v) > 10:
            raise ValueError('Maximum 10 tags allowed')
        for tag in v:
            if len(tag.strip()) < 2:
                raise ValueError('Each tag must be at least 2 characters')
            if len(tag.strip()) > 30:
                raise ValueError('Each tag must be at most 30 characters')
        return [tag.strip().lower() for tag in v]

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "title": "CS4153 Microservices Lecture",
                    "description": "Introduction to microservices architecture and design patterns",
                    "category": "Academic",
                    "start_date": "2025-09-14T14:00:00Z",
                    "end_date": "2025-09-14T15:30:00Z",
                    "location": "Hamilton Hall Room 517",
                    "virtual_link": "https://zoom.us/j/123456789",
                    "status": "planned",
                    "priority": "high",
                    "max_attendees": 150,
                    "organizer_email": "professor@columbia.edu",
                    "tags": ["computer-science", "education", "microservices"]
                }
            ]
        }
    }


class EventCreate(EventBase):
    """Creation payload for an Event."""
    
    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "title": "Final Project Presentations",
                    "description": "Students present their microservices projects",
                    "category": "Academic",
                    "start_date": "2025-12-10T13:00:00Z",
                    "end_date": "2025-12-10T16:00:00Z",
                    "location": "Computer Science Building Auditorium",
                    "status": "planned",
                    "priority": "high",
                    "max_attendees": 200,
                    "organizer_email": "ta@columbia.edu",
                    "tags": ["presentations", "final-project", "students"]
                }
            ]
        }
    }


class EventUpdate(BaseModel):
    """Partial update for an Event; supply only fields to change."""
    
    title: Optional[str] = Field(
        None,
        description="Event title",
        min_length=1,
        max_length=200,
        json_schema_extra={"example": "Updated Event Title"}
    )
    description: Optional[str] = Field(
        None,
        description="Event description",
        max_length=2000,
        json_schema_extra={"example": "Updated event description"}
    )
    category: Optional[EventCategoryType] = Field(
        None,
        description="Event category",
        json_schema_extra={"example": "Workshop"}
    )
    start_date: Optional[datetime] = Field(
        None,
        description="Event start date",
        json_schema_extra={"example": "2025-09-15T14:00:00Z"}
    )
    end_date: Optional[datetime] = Field(
        None,
        description="Event end date",
        json_schema_extra={"example": "2025-09-15T16:00:00Z"}
    )
    location: Optional[str] = Field(
        None,
        description="Event location",
        max_length=300,
        json_schema_extra={"example": "New Location"}
    )
    virtual_link: Optional[str] = Field(
        None,
        description="Virtual meeting link",
        json_schema_extra={"example": "https://teams.microsoft.com/..."}
    )
    status: Optional[EventStatus] = Field(
        None,
        description="Event status"
    )
    priority: Optional[EventPriority] = Field(
        None,
        description="Event priority"
    )
    max_attendees: Optional[int] = Field(
        None,
        description="Maximum attendees",
        ge=1,
        le=10000,
        json_schema_extra={"example": 200}
    )
    organizer_email: Optional[str] = Field(
        None,
        description="Organizer email",
        json_schema_extra={"example": "neworganizer@columbia.edu"}
    )
    tags: Optional[List[str]] = Field(
        None,
        description="Event tags",
        json_schema_extra={"example": ["workshop", "hands-on"]}
    )

    @validator('end_date')
    def validate_end_date(cls, v, values):
        """Ensure end_date is after start_date if both provided."""
        if v is not None and 'start_date' in values and values['start_date'] is not None:
            if v <= values['start_date']:
                raise ValueError('End date must be after start date')
        return v

    @validator('tags')
    def validate_tags(cls, v):
        """Validate tags if provided."""
        if v is not None:
            if len(v) > 10:
                raise ValueError('Maximum 10 tags allowed')
            for tag in v:
                if len(tag.strip()) < 2:
                    raise ValueError('Each tag must be at least 2 characters')
                if len(tag.strip()) > 30:
                    raise ValueError('Each tag must be at most 30 characters')
            return [tag.strip().lower() for tag in v]
        return v

    model_config = {
        "json_schema_extra": {
            "examples": [
                {"title": "Updated Workshop", "status": "active"},
                {"location": "Virtual Only", "virtual_link": "https://zoom.us/j/987654321"},
                {"priority": "critical", "max_attendees": 50}
            ]
        }
    }


class EventRead(EventBase):
    """Server representation returned to clients."""
    
    id: UUID = Field(
        default_factory=uuid4,
        description="Server-generated Event ID",
        json_schema_extra={"example": "87654321-4321-4321-8321-876543210987"}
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
                    "id": "87654321-4321-4321-8321-876543210987",
                    "title": "CS4153 Microservices Lecture",
                    "description": "Introduction to microservices architecture and design patterns",
                    "category": "Academic",
                    "start_date": "2025-09-14T14:00:00Z",
                    "end_date": "2025-09-14T15:30:00Z",
                    "location": "Hamilton Hall Room 517",
                    "virtual_link": "https://zoom.us/j/123456789",
                    "status": "planned",
                    "priority": "high",
                    "max_attendees": 150,
                    "organizer_email": "professor@columbia.edu",
                    "tags": ["computer-science", "education", "microservices"],
                    "created_at": "2025-01-15T10:20:30Z",
                    "updated_at": "2025-01-16T12:00:00Z"
                }
            ]
        }
    }
