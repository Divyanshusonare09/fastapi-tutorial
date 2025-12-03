from fastapi import FastAPI , Path , HTTPException ,Query
from pydantic import BaseModel , Field , computed_field 
from fastapi.responses import JSONResponse
from typing import Annotated , Literal , Optional
import json

app = FastAPI()    

class  Patient(BaseModel):

    id : Annotated[str , Field(..., description='Id of the patient',examples=['P001'])]
    name : Annotated[str, Field(...,description='name of the patient')]
    city : Annotated[str, Field(...,description='city where the patient is living ')]
    age : Annotated[int, Field(..., gt=0,lt=100,description='age of the patient')]
    gender : Annotated[Literal['male','female','others'],Field(..., description='gender of the patient')]
    height : Annotated[float , Field(...,gt=0, description='the height of the patient in mtrs')]
    weight : Annotated[float , Field(...,gt=0, description='the weight of the patient in kgs ')]
    

    @computed_field
    @property
    def bmi(self) -> float:
        bmi = round(self.weight/ (self.height**2),2)
        return bmi
    
    @computed_field
    @property
    def verdict(self)->str:
        if self.bmi < 18.5:
            return 'under weight'
        elif self.bmi < 25:
            return 'Normal'
        elif self.bmi<30:
            return 'Normal'
        else:
            return 'obese'

class Patient_update(BaseModel):
    name : Annotated[Optional[str] , Field(default=None)]
    city : Annotated[Optional[str],Field(default=None)]
    age : Annotated[Optional[int],Field(default=None)]
    gender : Annotated[Optional[Literal['male','female','others']],Field(default=None)]
    height : Annotated[Optional[int],Field(default=None)]
    weight : Annotated[Optional[int], Field(default=None)]






def load_data():
    with open ('patients.json' , 'r') as f :
        data = json.load(f)

    return data


@app.get("/") 
def hello():
    return {'message':'patient managment system API'}

@app.get("/about")
def about():
    return {'message':'a fully functional api to manage you patients record'}

@app.get("/view")
def view():
    data = load_data()
    return data



@app.get('/patient/{patient_id}') #{patient_id} is a variable, #dynamic segment
def view_patient(patient_id:str = Path(..., description='ID of the patient in the DB', example = 'P001')):
    data = load_data()


    if patient_id in data:
        return data[patient_id]
    raise HTTPException(status_code=404 , detail= 'patient not found ')
     

def save_data(data):
    with open('patients.json' , 'w') as f:
        json.dump(data , f)




@app.get('/sort')
def sort_patients(sort_by:str = Query(..., description  = 'sort on the basic of height , weight or bmi '), order: str = Query('asc' , description= 'sort in asc or desc order ')):

    valid_fields = ['height' , 'weight' , 'bmi']

    if sort_by not in valid_fields:
        raise HTTPException(status_code=400, detail = f'invalid field select from {valid_fields}')
 
 
    if order not in ['asc' , 'desc']:
        raise HTTPException(status_code=400 , detail= 'invalid order select between asc and desc' )
    
    data = load_data()

    sort_order = True if order == 'desc' else False

    sorted_data = sorted(data.values(), key=lambda x: x.get(sort_by, 0), reverse=sort_order)
    return sorted_data

@app.post('/create') # patient is the varible name : Patient is our pydantic class
def create_patient(patient: Patient): 

    #load exixting data-------
    data = load_data()

    #check id the patient already exist---------
    if patient.id in data:
        raise HTTPException(status_code=400,detail='patient already exists ')

    data[patient.id] = patient.model_dump(exclude=['id'])

    save_data(data)

  
    return JSONResponse(status_code= 201 , content = {'message':'patient created successfully'})

 

@app.put('/update/{patient_id}')
def update_user(patient_id : str , patient_update:Patient_update):

    data = load_data()
    if patient_id not in data:
        return HTTPException(status_code=404,detail='patient not exist')
    
    patient_exist_data = data[patient_id]

    patient_updated_data = patient_update.model_dump(exclude_unset=True)

    for key , value in patient_updated_data.items():
        patient_exist_data[key] = value


    patient_exist_data['id'] = patient_id
    updated_patient_object   =  Patient(**patient_exist_data) 

    patient_updated_data = updated_patient_object.model_dump(exclude={'id'}) 
    
    data[patient_id] = patient_updated_data

    save_data(data)

    return JSONResponse(status_code=200 , content={'message' : "patient added succesfully"})




@app.delete("/delete/{patient_id}")
def patient_data(patient_id : str):

    #load data
    data = load_data()

    if patient_id not in data:
        raise HTTPException ( status_code=404 , detail= 'patient not found')
    
    del data[patient_id]

    save_data(data)

    return JSONResponse(status_code=200 , content= {'message' : 'patient deleted'})
    

