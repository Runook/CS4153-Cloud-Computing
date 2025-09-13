# Sprint Completion Status Report

**Student Name:** Jiaxuan Chen

**Sprint Number:** Sprint 0

**Duration:** September 9, 2025 – September 14, 2025

**Report Date:** September 13, 2025

---

## 1. Sprint Goal

**Defined Goal:**

1. Clone Professor Ferguson's *Simple Microservices Repository*.
2. Create a project that is my version using two different resources.
   a. Copy the structure of Professor Ferguson's repository
   b. Define two models.
   c. Implement "API first" definition by implementing placeholder routes for each resource:
      i. GET /&lt;resource&gt;
      ii. POST /&lt;resource&gt;
      iii. GET /&lt;resource&gt;/{id}
      iv. PUT /&lt;resource&gt;/{id}
      v. DELETE /&lt;resource&gt;/{id}
   d. Annotate models and paths to autogenerate OpenAPI document.
   e. Tested OpenAPI document dispatching to methods.

**Outcome:** **Achieved**

**Notes:** Successfully implemented two new resource models (Organization and Event) with comprehensive annotations and complete REST API endpoints. Built upon existing Person, Address, and Health models that were already in the project.

---

## 2. Completed Work

### Resource 1: Organization Model

```python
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
```

**Organization Annotations:**
- `OrgTypeType`: Custom annotated type with regex validation
- `HttpUrl`: Pydantic URL validation for website field
- `EmailStr`: Email format validation
- Field constraints: `min_length`, `max_length`, `ge`, `le`

### Resource 2: Event Model

```python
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
    status: EventStatus = Field(
        default=EventStatus.PLANNED,
        description="Current event status"
    )
    priority: EventPriority = Field(
        default=EventPriority.MEDIUM,
        description="Event priority level"
    )
    location: Optional[str] = Field(
        None,
        description="Event location or venue",
        max_length=300,
        json_schema_extra={"example": "Hamilton Hall Room 517, Columbia University"}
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
```

**Event Annotations:**
- `EventStatus` & `EventPriority`: Custom Enum types for controlled values
- `EventCategoryType`: Custom annotated type with regex validation
- Custom validators:
  - `validate_end_date`: Business logic validation ensuring end_date > start_date
  - `validate_tags`: Complex validation for tag format and limits
- Advanced field constraints and datetime handling

main.py Routes

### Organization Routes

```python
@app.post("/organizations", response_model=OrganizationRead, status_code=201)
def create_organization(organization: OrganizationCreate):
    """Create a new organization."""
    org_read = OrganizationRead(**organization.model_dump())
    organizations[org_read.id] = org_read
    return org_read

@app.get("/organizations", response_model=List[OrganizationRead])
def list_organizations(
    name: Optional[str] = Query(None, description="Filter by organization name"),
    organization_type: Optional[str] = Query(None, description="Filter by organization type"),
    founded_year: Optional[int] = Query(None, description="Filter by founded year"),
    email: Optional[str] = Query(None, description="Filter by email"),
):
    """Get all organizations with optional filtering."""
    results = list(organizations.values())
    
    if name is not None:
        results = [o for o in results if name.lower() in o.name.lower()]
    if organization_type is not None:
        results = [o for o in results if o.organization_type == organization_type]
    if founded_year is not None:
        results = [o for o in results if o.founded_year == founded_year]
    if email is not None:
        results = [o for o in results if o.email == email]
    
    return results

@app.get("/organizations/{organization_id}", response_model=OrganizationRead)
def get_organization(organization_id: UUID):
    """Get a specific organization by ID."""
    if organization_id not in organizations:
        raise HTTPException(status_code=404, detail="Organization not found")
    return organizations[organization_id]

@app.patch("/organizations/{organization_id}", response_model=OrganizationRead)
def update_organization(organization_id: UUID, update: OrganizationUpdate):
    """Update an existing organization."""
    if organization_id not in organizations:
        raise HTTPException(status_code=404, detail="Organization not found")
    stored = organizations[organization_id].model_dump()
    stored.update(update.model_dump(exclude_unset=True))
    # Update the updated_at timestamp
    stored['updated_at'] = datetime.utcnow()
    organizations[organization_id] = OrganizationRead(**stored)
    return organizations[organization_id]

@app.delete("/organizations/{organization_id}", status_code=204)
def delete_organization(organization_id: UUID):
    """Delete an organization."""
    if organization_id not in organizations:
        raise HTTPException(status_code=404, detail="Organization not found")
    del organizations[organization_id]
```

### Event Routes

```python
@app.post("/events", response_model=EventRead, status_code=201)
def create_event(event: EventCreate):
    """Create a new event."""
    event_read = EventRead(**event.model_dump())
    events[event_read.id] = event_read
    return event_read

@app.get("/events", response_model=List[EventRead])
def list_events(
    title: Optional[str] = Query(None, description="Filter by event title (partial match)"),
    category: Optional[str] = Query(None, description="Filter by event category"),
    status: Optional[str] = Query(None, description="Filter by event status"),
    priority: Optional[str] = Query(None, description="Filter by event priority"),
    location: Optional[str] = Query(None, description="Filter by location (partial match)"),
    organizer_email: Optional[str] = Query(None, description="Filter by organizer email"),
    start_date_from: Optional[str] = Query(None, description="Filter events starting from this date (YYYY-MM-DD)"),
    start_date_to: Optional[str] = Query(None, description="Filter events starting before this date (YYYY-MM-DD)"),
):
    """Get all events with optional filtering."""
    results = list(events.values())
    
    if title is not None:
        results = [e for e in results if title.lower() in e.title.lower()]
    if category is not None:
        results = [e for e in results if e.category == category]
    if status is not None:
        results = [e for e in results if e.status == status]
    if priority is not None:
        results = [e for e in results if e.priority == priority]
    if location is not None:
        results = [e for e in results if e.location and location.lower() in e.location.lower()]
    if organizer_email is not None:
        results = [e for e in results if e.organizer_email == organizer_email]
    
    # Date range filtering
    if start_date_from is not None:
        try:
            from_date = datetime.fromisoformat(start_date_from + "T00:00:00")
            results = [e for e in results if e.start_date >= from_date]
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid start_date_from format. Use YYYY-MM-DD")
    
    if start_date_to is not None:
        try:
            to_date = datetime.fromisoformat(start_date_to + "T23:59:59")
            results = [e for e in results if e.start_date <= to_date]
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid start_date_to format. Use YYYY-MM-DD")
    
    return results

@app.get("/events/{event_id}", response_model=EventRead)
def get_event(event_id: UUID):
    """Get a specific event by ID."""
    if event_id not in events:
        raise HTTPException(status_code=404, detail="Event not found")
    return events[event_id]

@app.patch("/events/{event_id}", response_model=EventRead)
def update_event(event_id: UUID, update: EventUpdate):
    """Update an existing event."""
    if event_id not in events:
        raise HTTPException(status_code=404, detail="Event not found")
    stored = events[event_id].model_dump()
    stored.update(update.model_dump(exclude_unset=True))
    # Update the updated_at timestamp
    stored['updated_at'] = datetime.utcnow()
    events[event_id] = EventRead(**stored)
    return events[event_id]

@app.delete("/events/{event_id}", status_code=204)
def delete_event(event_id: UUID):
    """Delete an event."""
    if event_id not in events:
        raise HTTPException(status_code=404, detail="Event not found")
    del events[event_id]
```

## Links to Recording of Demo

[To be provided - Your Demo Video URL]

## Link to GitHub Repository  

[To be provided - Your GitHub Repository URL]
3. Incomplete Work ❌

Items planned but not completed:

- None - All planned work was successfully completed within the sprint timeframe.

---



