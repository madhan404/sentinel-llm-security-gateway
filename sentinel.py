def sentinel_gateway(user_prompt):
    rules={
        "madhan@gmail.com":"[enail]",
        "4637832":"[dbpass]",
        "secretoken12kh":"[apikey]"
    }
    for key, values in rules.items():
        if key not in rules:
            return 'key not in values'
        else:
            user_prompt = user_prompt.replace(key,values)
    return user_prompt,rules

user_prompt = 'my mailid is madhan@gmail.com and dppass is 4637832 , so apikey is secretoken12kh'
op, hist = sentinel_gateway(user_prompt)
print(f' op : {op}')
print(f' history : {hist}')

