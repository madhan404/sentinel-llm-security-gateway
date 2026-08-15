# list in python
# city = ['nam1','mam2','name3']

# city.append('okalaholii')
# for tatu in city:
#     print(f'naems all:: {tatu}')
# del city[2]
# print(city)
# city.insert(1,'cahgedddd')
# city.insert(4,'cahgedddd')
# print(city)

#dictioneary

# dict ={
#     'name':'kavi papa',
#     'role':'s/w developer'
# }
# print (dict['name'])
# # dict.append('age',25) # this is not possible in dict

# dict['doialogue'] = 'nammedha'
# print (dict)
# # dict.delete('dialogue') # this is not possible in dict
# dict['doialogue'] = 'we'
# print(dict)
# del dict['doialogue']
# print(dict)

# # for deleting pair alone not key in dcitionary 
# dict.pop('role')
# print(dict)


# challenge 1 :

# project ={
#     'title':'sentinential llm',
#     'status':'not started',
#     'difucutly':'medium'
# }

# print(f'proje is {project}')
# project['status'] = 'inprohress'
# print(f'proje updated:: {project}')

# del project['status']
# print(project)
# project.pop('difucutly')
# print(project)

# project['role'] = 'vibe coder'
# print(project)
# project['role'] = 'not anymore a vibe coder'
# print(project['role'])


# list = ['kavi ma','kavi papa','kavi thangoo']

# for li in list:
#     print(f'nama {li}')
# list.insert(2,'kavimaa')
# print(list)
# list.append('new kavi')
# # del list[2]
# print(list)

# #dictnr
# dictr = {
#     'name':'kav',
#     'role':'s/w developer'
# }

# dictr

# list = ["cd","bg"]
# list.append("chennia")
# list.insert(1,'mlala')
# for l in list:
#     print(f'iwt 2 wrk in cty :{l}')
#     # del l[1]    this l has value of cd followed by one by one bg ,chennai right ? so del l[1] means u saying to delete 1st character of a string in the l which is cd delete c is ur code.. though python strgs or immutable u cant 
#     l0 = l[0] + l[2:]
#     l00 = l[0] + l[1]

#     slicepy = l[2:4]
#     print(f'l0 :{l0}')
#     print(f'l00 :{l00}')
#     print(f'slicepy :{slicepy}')

# # list.insert(1,"mlaaa")
# print(f'lists {list}')

# discts ={
#     'name':'kavi',
#     'relation':'papa',
#     'relatiodn':'papa',
# }
# discts['etst']='kavimaaa'
# name = discts.pop('name')
# print(f'discts {discts}')
# print(f'namepopped {name}')
# del discts['relatiodn']
# print(f'discts {discts}')


# def projf(omala):
#     if(omala["sts"] == 'not'):
#         print(f'project is not started')
#         return 1
#     elif(omala["sts"] == 'inprog'):
#         print(f'inprog')
#         return 2
#     else:
#         print(f'task coplete')
#         return 3

# projdict ={
#     "project":'codhub',
#     "sts":"inprog"
# }

# op = projf(projdict)
# print(f'enga da {op}')


# def safe(prompt):
#     if(prompt == 'password'):
#         return "BLOCKED: Contains sensitive data!"
#     else:
#         return "APPROVED: Prompt is clean."

# prompt = 'password'
# # safe(prompt)
# print(f'op is {safe(prompt)}')


# 🚨 Challenge 2: The Interview Filter Test
# def is_prompt_safe(prompt):
#     # 1. Check if the word "password" is in the prompt (make it lowercase to match safely)
#     if "password" in prompt.lower():
#         print(f'{prompt.lower()}')
#         return "BLOCKED: Contains sensitive data!"
#     else:
#         return "APPROVED: Prompt is clean."

# prompt = "Reset my system password to Admin123"
# op = is_prompt_safe(prompt)
# print(f'{op}')
# # --- TEST CASES (Run these to see if your code works) ---
# # print(is_prompt_safe("Hey AI, what is capital of France?")) 
# # Should print: APPROVED: Prompt is clean.

# print(is_prompt_safe("Reset my system password to Admin123")) 
# Should print: BLOCKED: Contains sensitive data!


# 🚨 Challenge 3: The Multi-Keyword Redactor
# def cleanse_text(input_sentence,blacklist):
#     for words in blacklist:
#         print(f'vaartahi :: {words}')
#         if words in input_sentence.lower():
#             input_sentence = input_sentence.replace(words,"[REDACTED]")
#             # print(f'EXPECTED OUTPUT: {input_sentence}')
#     return input_sentence

# # --- TEST RUN ---
# input_sentence = "Do not share the password or the api_key in public channels."
# blacklist = ["password", "api_key"]

# output = cleanse_text(input_sentence, blacklist)
# print(output) 
# # EXPECTED OUTPUT: "Do not share the [REDACTED] or the [REDACTED] in public channels."


# 🚨 Challenge 4: The Mapping Engine
def sanitize_with_metadata(raw_prompt, secure_rules):
    for key, value in secure_rules.items():
        if key in raw_prompt:
          raw_prompt = raw_prompt.replace(key,value)
        else:
          return 0  
        print(f'{raw_prompt}')
    return raw_prompt

# --- RUN THIS TEST IN VS CODE ---
# raw_prompt = "Send an invoice to Anand at anand@company.com immediately."
raw_prompt = "Send an invoice to Anand at anand@company.com immediately."
secure_rules = {
    "anand@company.com": "[EMAIL_ADDRESS]",
    "Anand": "[USER_NAME]"
}

# Write your function so it processes the dictionary keys and values
cleaned_output = sanitize_with_metadata(raw_prompt, secure_rules)
print(cleaned_output)

# EXPECTED OUTPUT: "Send an invoice to [USER_NAME] at [EMAIL_ADDRESS] immediately."

