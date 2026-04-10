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

pipe = pipeline("text-classification", "NCHS/SANDS")
print( pipe(responses) )

df    = pd.read_excel('OutputData/hackfest_20231127_Categozied.xlsx', sheet_name = 'df')
flag1 = (~ ( pd.isnull(df['qcheck_en']) )  )
df1 = df[flag1]

print(type(responses))
responses     = df['qcheck_en'].tolist()
responses_str = [str(item) for item in responses]

pipe = pipeline("text-classification", "NCHS/SANDS")
print( pipe(responses_str[:200]) )
