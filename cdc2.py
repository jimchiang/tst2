from transformers import AutoTokenizer, AutoModelForSequenceClassification
import torch
import pandas as pd



# Load the model
model_location = "NCHS/SANDS"
model = AutoModelForSequenceClassification.from_pretrained(model_location)
tokenizer = AutoTokenizer.from_pretrained(model_location)


# Create example responses to test
responses = [
    "sdfsdfa",
    "idkkkkk",
    "Because you asked",
    "I am a cucumber",
    "My job went remote and I needed to take care of my kids",
]

df    = pd.read_excel('OutputData/hackfest_20231127_Categozied.xlsx', sheet_name = 'df')
flag1 = (~ ( pd.isnull(df['qcheck_en']) )  )
df1 = df[flag1]

print(type(responses))
print(responses)

responses = df['qcheck_en'].tolist()

#print(type(responses))
#print(responses)

# Run the model and compute a score for each response
with torch.no_grad():
    tokens = tokenizer(responses[:200], padding=True, truncation=True, return_tensors="pt")
    output = model(**tokens)
    scores = torch.softmax(output.logits, dim=1).numpy()

Xlsx_Output = pd.ExcelWriter('./OutputData/hackfest_1.xlsx', engine='xlsxwriter')

# Display the scores in a table
columns = ["Gibberish", "Uncertainty", "Refusal", "High-risk", "Valid"]
df = pd.DataFrame(scores, columns=columns)
df.index.name = "Response"
#print(df)
df1.to_excel(Xlsx_Output, sheet_name='CInput', index_label='indx')
df.to_excel(Xlsx_Output, sheet_name='COutput', index_label='indx')

Xlsx_Output.close()

