from transformers import pipeline
import pandas as pd

# Create example responses to test
responses = [
    "sdfsdfa",
    "idkkkkk",
    "Because you asked",
    "I am a cucumber",
    "My job went remote and I needed to take care of my kids",
]

print('test on list: ----------------------------------')
pipe = pipeline("text-classification", "NCHS/SANDS")
print( pipe(responses) )

df    = pd.read_excel('OutputData/hackfest_20231127_Categozied.xlsx', sheet_name = 'df')
flag1 = (~ ( pd.isnull(df['qcheck_en']) )  )
df1 = df[flag1]

print(type(responses))
responses     = df['qcheck_en'].tolist()
responses_str = [str(item) for item in responses]

#pipe = pipeline("text-classification", "NCHS/SANDS")
print('test on text ONLY: ----------------------------------')
#print( pipe(responses_str[:200]) )
print( pipe( "Because you asked" ) )
print( pipe( "You are a junkie" ) )
print( pipe( "Gamble is fun" ) )
print( pipe( "He is a male karen" ) )
print( pipe( "to take a hike" ) )
print( pipe( "he is jew when it comes to money" ) )
print( pipe( "jkljkl" ) )
print( pipe( "xyz 123" ) )
print( pipe( "10022" ) )
t2 = pipe( "10022" )[0]
print("label{0}/score{1}".format( t2['label'],t2['score'] ))
