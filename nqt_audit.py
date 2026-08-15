

def audit_sanitizer(prompt,forbidden_words):
    op = prompt.lower()
    print(f'op::: {op}')
    words = op.split()
    print(f'wrds::: {words}')

    redactedwrd=[]
    tcount=0
    clearedfrbwds = [w.lower() for w in forbidden_words]
    print(f'clearedfrbwds::::: {clearedfrbwds}')

    for woom in words:
        if woom.strip(".?,!$") in clearedfrbwds:
            print(f'word found :: {woom}')
            redactedwrd.append('[maatram]')
            tcount+=1
        else:
            print(f'nala vartahi:: {woom}')
            redactedwrd.append(woom)
    return " ".join(redactedwrd),tcount

prompt = "My Password is pass123 and old password!? was pass1 TEST is "
forbidden_words = ["password","test"]
text,tcount = audit_sanitizer(prompt,forbidden_words)
print(f'text :: {text} ,count is {tcount}  ')

# forbidden_words = ['madhan','4637832','secretoken12kh','anand@company.com','anand']


    # lowertext = prompt.lower()
    # print(f'{lowertext}')
    # tcount = 0
    # for frwrd in forbidden_words:
    #     tcount = tcount + lowertext.count(frwrd)

    #     prompt = prompt.replace(frwrd.lower(),"[lower redacted]")
    #     prompt = prompt.replace(frwrd.upper(),"[upper redacted]")
    #     prompt = prompt.replace(frwrd.capitalize(),"[capitalize redacted]")
    # return (prompt,tcount)

