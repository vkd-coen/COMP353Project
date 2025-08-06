from pydantic import BaseModel, Field, constr
from datetime import date
from typing import Optional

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

class SecondaryFamilyMemberBase(BaseModel):
    firstName:        str
    lastName:         str
    secondarySSN:     int
    telephoneNumber:  constr(pattern="^(514|479|450)[0-9]{7}$")
    email:            Optional[str]

class SecondaryFamilyMemberCreate(SecondaryFamilyMemberBase):
    pass

class SecondaryFamilyMemberOut(SecondaryFamilyMemberBase):
    pass


class ClubMemberBase(BaseModel):
    firstName:                str
    lastName:                 str
    dateOfBirth:              date
    height:                   Optional[float]
    weight:                   Optional[float]
    SSN:                      int
    medicareCardNumber:       Optional[str]
    telephoneNumber:          constr(pattern="^(514|479|450)[0-9]{7}$")
    address:                  Optional[str]
    city:                     Optional[str]
    province:                 Optional[str]
    postalCode:               Optional[str]
    location:                 Optional[str]
    familyMember:             Optional[int]
    secondaryFamilyMemberSSN: Optional[int]
    gender:                   Optional[constr(pattern="^(Male|Female)$")]
    relationship:             Optional[constr(
                                pattern="^(Father|Mother|Grandfather|Grandmother|Tutor|Partner|Friend|Other)$"
                             )]
    secondaryRelationship:     Optional[constr(
                                pattern="^(Father|Mother|Grandfather|Grandmother|Tutor|Partner|Friend|Other)$"
                             )]
    email:                    str

class ClubMemberCreate(ClubMemberBase):
    pass

class ClubMemberOut(ClubMemberBase):
    clubMembershipNumber: int

class HobbyBase(BaseModel):
    clubMembershipNumber: conint(gt=0)
    hobby:               constr(min_length=1, max_length=50)

class HobbyCreate(HobbyBase):
    pass

class HobbyUpdate(BaseModel):
    originalKey: str                      # “member|hobby”
    clubMembershipNumber: Optional[int]
    hobby:               Optional[str]

class PaymentDetailBase(BaseModel):
    clubMembershipNumber: conint(gt=0)
    paymentDate:          date
    amountOfPayment:      confloat(gt=0)
    methodOfPayment:      Literal['cash','debit','credit']
    dateOfMembershipPayment: Optional[date]
    locationName:         Optional[str]

class PaymentDetailCreate(PaymentDetailBase):
    pass

class PaymentDetailUpdate(BaseModel):
    paymentId:               conint(gt=0)
    clubMembershipNumber:    Optional[int]
    paymentDate:             Optional[date]
    amountOfPayment:         Optional[float]
    methodOfPayment:         Optional[Literal['cash','debit','credit']]
    dateOfMembershipPayment: Optional[date]
    locationName:            Optional[str]