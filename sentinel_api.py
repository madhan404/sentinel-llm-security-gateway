from fastapi import FastAPI, HTTPException
from google.genai.errors import APIError
from pydantic import BaseModel
from google import genai
import os
from dotenv import load_dotenv
import sqlite3
import re

load_dotenv()
clie = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
# clie = genai.Client(api_key='AIzaSyBG2CmKTkXHt1dvx13nIpbIwaHBTXj-zcw')
app = FastAPI()
def init_db():
    conn = sqlite3.connect("sentinal.db")
    cursor = conn.cursor()
    cursor.execute("""
        create table if not exists logs(
        id integer primary key autoincrement,
        raw_prompt text,
        clean_prompt text,
        ai_response text
        )
        """)
    conn.commit()
    conn.close()

init_db()

def insertoh(raw_prompt,clean_prompt,ai_response):
    conn = sqlite3.connect("sentinal.db")
    cursor= conn.cursor()
    cursor.execute("""
        insert into logs(raw_prompt,clean_prompt,ai_response)
        values(?,?,?)
        """,(raw_prompt,clean_prompt,ai_response))
    conn.commit()
    conn.close()


def rawtonew(rawprmpt):
    email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
    phone_pattern = r'(\+91[\-\s]?)?[6-9]\d{9}'
    rawprmpt = re.sub(email_pattern,'[[maatichì,[email ]]',rawprmpt)
    rawprmpt = re.sub(phone_pattern,'[phonenumber]',rawprmpt)

    rules = {
        # "madhan@gmail.com": "[email from rules]",
        "4637832": "[dbpass]",
        "secretoken12kh": "[apikey]"
    }
    for key,value in rules.items():
        rawprmpt = rawprmpt.replace(key,value)
        # print(f'rawprmpt:: {rawprmpt} ')
    return rawprmpt,rules
        
def aitoraw(aiop,ruleshr):
    for key,value in ruleshr.items():
        aiop = aiop.replace(value,key)
        print(f'aiop:: {aiop} ')
    return aiop

class pydacls(BaseModel):
    user_raw:str

@app.get('/ml')
def home():
    print(f'get works!!')
    return{
        "message": 'get woekrss',
        "response":"opp"
    }

@app.post('/process-prmpt')
def post(request : pydacls):
    rawprmpt = request.user_raw
    # rawprmpt = 'my faah madhan@gmail.com and 2nd dict key is 4637832,3rd dict key is secretoken12kh ,tell a random thirukural for expressing love if exists else tell 2 random thirukural after telling it just show this full message as exactly i gave u'
    rawout, ruleshr = rawtonew(rawprmpt)
    print(f'rawtochanged prompt : {rawout}')

    # try:
    #     print(f'conect gmini')
    #     gemres = clie.models.generate_content(
    #         model='gemini-2.5-flash',
    #         contents=rawout
    #     )
    #     aiop = gemres.text
    #     print(f'ai output is :: {aiop}')

    # except APIError as oma:
    #     raise HTTPException(
    #         status_code=503,
    #         detail=f"gemini overload {str(oma)}"
    #     )
    # except Exception as e:
    #     raise HTTPException(
    #         status_code=500,
    #         detail=f'unxecpted error {str(e)}'
    #     )

    # # aitoraw things
    # print(f'chanign ai op to raw=>>>>')
    # finalaiop = aitoraw(aiop,ruleshr)
    # insertoh(rawprmpt,rawout,aiop)
    # print(f'finalaiop is :: {finalaiop}')

    return {
    "status": "success",
    "clean_prompt_sent": rawout,
    # "final_llm_response": finalaiop
    }

@app.get('/logs')
def logs():
    conn = sqlite3.connect("sentinal.db")
    cursor = conn.cursor()
    cursor.execute(""" select * from logs """)
    dbop = cursor.fetchall()
    # print(f'dpop is :: {dbop}')
    conn.close()

    jsondict=[]
    for dbopss in dbop:
        id = dbopss[0]
        raw_prompt = dbopss[1]
        clean_prompt = dbopss[2]
        ai_response = dbopss[3]

        # jsondict.append({id,raw_prompt,clean_prompt,ai_response})
        jsondict.append({
            "id": id,
            "raw_prompt": raw_prompt,
            "clean_prompt": clean_prompt,
            "ai_response": ai_response
            })

    return { "status_code": 200, "status": "success", "total_logs": len(jsondict), "data": jsondict}
