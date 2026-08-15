import os
from google import genai
import os
from dotenv import load_dotenv
load_dotenv()
cli = genai.Client()
# AIzaSyBG2CmKTkXHt1dvx13nIpbIwaHBTXj-zcw

def rawtonew(rawprmpt):
    rules = {
        "madhan@gmail.com": "[email]",
        "4637832": "[dbpass]",
        "secretoken12kh": "[apikey]"
    }
    for key,value in rules.items():
        rawprmpt = rawprmpt.replace(key,value)
    return rawprmpt, rules

def aitoraw(aiop,ruleshr):
    for key,values in ruleshr.items():
        aiop = aiop.replace(key,values)
    return aiop

rawprmpt = 'my faah madhan@gmail.com and 2nd dict key is 4637832,3rd dict key is secretoken12kh ,tell a random thirukural for expressing love if exists else tell 2 random thirukural after telling it just show this full message as exactly i gave u'
rawout, ruleshr = rawtonew(rawprmpt)
print(f'rawtochanged prompt : {rawout}')


# sent changed prmpt to ai 
print(f'connecting too000 gemini')
res = cli.models.generate_content(
    model='gemini-2.5-flash',
    contents=rawout
)

aiop = res.text
print(f'ai output is :: {aiop}')

# aitoraw things
print(f'chanign ai op to raw=>>>>')
finalaiop = aitoraw(aiop,ruleshr)
print(f'finalaiop is :: {finalaiop}')