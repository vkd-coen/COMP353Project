from pydantic import BaseModel, Field, constr
from datetime import date

class LocationBase(BaseModel):
    name:           constr(max_length=100)
    type:           constr(pattern="^(Head|Branch)$")
    address:        str
    city:           str
    province:       str
    postalCode:     str
    phoneNumbers:   constr(pattern="^(514|479|450)[0-9]{7}$")
    webAddress:     str
    capacity:       int

class LocationCreate(LocationBase):
    pass

class LocationUpdate(LocationBase):
    pass

class LocationOut(LocationBase):
    pass


class FamilyMemberBase(BaseModel):
    firstName:           str
    lastName:            str
    dateOfBirth:         date
    medicareCardNumber:  str
    telephoneNumber:     constr(pattern="^(514|479|450)[0-9]{7}$")
    address:             str
    city:                str
    province:            str
    postalCode:          str
    email:               str
    location:            str

class FamilyMemberCreate(FamilyMemberBase):
    SSN: int = Field(..., alias="SSN")

class FamilyMemberUpdate(FamilyMemberBase):
    SSN: int

class FamilyMemberOut(FamilyMemberBase):
    SSN: int
