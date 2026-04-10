from transformers import pipeline
import pandas as pd

def main():
    #warnings.simplefilter('ignore')
    Xlsx_Output = pd.ExcelWriter('./OutputData/hackfest_20231127_Categozied_Mar24.xlsx', engine='xlsxwriter')
    df    = pd.read_excel('OutputData/hackfest_20231127_Categozied.xlsx', sheet_name = 'df')

    pipe = pipeline("text-classification", "NCHS/SANDS")

    df[ 'qcheck_en_Gibberish'] = None
    df[ 'qcheck_en_Valid'] = None
    df[ 'qcheck_en_High-risk'] = None
    df[ 'qcheck_en_Refusal'] = None
    df[ 'x01_2_en_Gibberish'] = None
    df[ 'x01_2_en_Valid'] = None
    df[ 'x01_2_en_High-risk'] = None
    df[ 'x01_2_en_Refusal'] = None
    df[ 'x01_3_en_Gibberish'] = None
    df[ 'x01_3_en_Valid'] = None
    df[ 'x01_3_en_High-risk'] = None
    df[ 'x01_3_en_Refusal'] = None
    for index, row in df.iterrows():
        print( "Processing\t" + str(index) + ' of ' +  str(len(df.index)) + '\t' + str(row['qcheck']) + '\t' + str(row['x01_2']) + '\t' + str(row['x01_3']) + '\t')
            
        txt      = str(row['qcheck_en']).strip()
        if not pd.isnull(row['qcheck_en']) and len(txt) > 0:
            try:
                t2    = q_score(txt,pipe)
                lbl   = t2['label']
                score = t2['score']
                df.loc[index, 'qcheck_en'+lbl] = score
            except:
                pass
        txt      = str(row['x01_2_en']).strip()
        if not pd.isnull(row['x01_2_en']) and len(txt) > 0:
            try:
                t2    = q_score(txt,pipe)
                lbl   = t2['label']
                score = t2['score']
                df.loc[index, 'x01_2_en'+lbl] = score
            except:
                pass
        txt      = str(row['x01_3_en']).strip()
        if not pd.isnull(row['x01_3_en']) and len(txt) > 0:
            try:
                t2    = q_score(txt,pipe)
                lbl   = t2['label']
                score = t2['score']
                df.loc[index, 'x01_3_en'+lbl] = score
            except:
                pass

    df.to_excel(Xlsx_Output, sheet_name='df', index_label='keyword', startcol=0)
    Xlsx_Output.close()

def q_score(txt,pipe):
    t2 = pipe( txt )[0]
    print("label{0}/score{1}".format( t2['label'],t2['score'] ))
    return pipe( txt )

if __name__ == "__main__":
    main()
