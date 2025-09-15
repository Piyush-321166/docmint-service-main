# from fastapi import APIRouter, HTTPException

# from docmintservice.model.business_user_record import BusinessUser as BusinessUserModel
# from docmintservice.domain.business_user_schema import BusinessUserCreate, BusinessUserUpdate, BusinessUser

# router = APIRouter(prefix="/business_users", tags=["Business Users"])
# db = None  # TODO Fix this


# @router.get("/", response_model=list[BusinessUser], operation_id="get_business_users_v2")
# def get_business_users():
#     return db.query(BusinessUserModel).all()


# @router.post("/", response_model=BusinessUser, operation_id="create_business_user_v2")
# def create_business_user(business_user: BusinessUserCreate, ):
#     db_business_user = BusinessUserModel(**business_user.dict())
#     db.add(db_business_user)
#     db.commit()
#     db.refresh(db_business_user)
#     return db_business_user


# @router.put("/{business_user_id}", response_model=BusinessUser, operation_id="update_business_user_v2")
# def update_business_user(business_user_id: int, business_user: BusinessUserUpdate, ):
#     db_business_user = db.query(BusinessUserModel).filter(
#         BusinessUserModel.business_user_id == business_user_id).first()
#     if not db_business_user:
#         raise HTTPException(status_code=404, detail="Business User not found")

#     for var, value in vars(business_user).items():
#         if value is not None:
#             setattr(db_business_user, var, value)

#     db.commit()
#     db.refresh(db_business_user)

#     return db_business_user


# @router.delete("/{business_user_id}", operation_id="delete_business_user_v2")
# def delete_business_user(business_user_id: int, ):
#     db_business_user = db.query(BusinessUserModel).filter(
#         BusinessUserModel.business_user_id == business_user_id).first()
#     if not db_business_user:
#         raise HTTPException(status_code=404, detail="Business User not found")

#     db.delete(db_business_user)
#     db.commit()

#     return {"message": "Business User deleted successfully"}
