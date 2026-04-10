import datetime, pandas, os, time, glob, sys, re, platform, warnings, httpcore
from googletrans import Translator, constants
#import slugify
#from cuss_inspect import predict, predict_prob
from nostril import nonsense
#from nostril import nonsense_detector as nd
#import enchant
import xlrd
import openpyxl
from pprint import pprint
from nltk.corpus import words
from nltk.metrics import edit_distance
import string
import nltk
import time
import googletrans as gt
from profanity_check import predict, predict_prob
#nltk.download('words')
#from fuzzywuzzy import fuzz
#import Levenshtein
from transformers import pipeline, set_seed
import sqlite3
import xlwings as xw
from xlwings.utils import rgb_to_int
from nltk.tokenize import word_tokenize

nltk.download('punkt')

def main():
    print('system info-----------------------------------------------------------------------------------')
    setattr(httpcore, 'SyncHTTPTransport', 'AsyncHTTPProxy')
    warnings.simplefilter('ignore')
    os.environ['CURL_CA_BUNDLE'] = ''
    os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'

    print("pandas version: {0} & googletrans: {1} & enchant: {2}".format(pandas.__version__,gt.__version__,"enchant"))
    print("python system: {0}".format(sys.version))
    print("[{0}],[{1}],[{2}],[{3}],[{4}],[{5}],[{6}]".format("system log:",platform.python_version(), platform.processor(), platform.system(),platform.node(), platform.machine(),platform.python_branch()))
    print('system info-----------------------------------------------------------------------------------')
    Xlsx_Output = pandas.ExcelWriter('./OutputData/hackfest_20231127_Categozied_HF_Lvl_M31_AsusLocal.xlsx', engine='xlsxwriter')
    conn = sqlite3.connect('./OutputData/hackfest24.sqlite')
    for infile in glob.glob("./InputData/hackfest_20231127_Categozied_HF_M31.xlsx"): 
        print(infile,"\t")

    outputfile = './OutputData/hackfest_20231127_Categozied_HF_Lvl_M31_Highlight_AsusLocal.xlsx'

    df = load_xlsx_sheet(infile,'df')

    df['MrgLen'] = df['Mrg'].str.len()
    df ['Lvl1'] = False
    df ['Lvl2'] = False
    df ['Lvl3'] = False
    df ['Lvl4'] = False
    df ['Lvl5'] = False
    df ['Lvl6'] = False
    df ['Lvl7'] = False
    df ['Lvl8'] = False
    df [ 'qcheck_isAI' ] = 0
    df [ 'x01_2_isAI'  ] = 0
    df [ 'x01_3_isAI'  ] = 0

    df ['QScore'] = 4
    df ['QStatus'] = 'Gibberish/Profanity/Offensive Language'

    flag0 = ( df[ 'Flag' ] )
    flag1 = ( df[ 'qcheck_en_Lbl' ] == 'Gibberish' )
    flag2 = ( df[ 'x01_2_en_Lbl'  ] == 'Gibberish' )
    flag3 = ( df[ 'x01_2_en_Lbl'  ] == 'Gibberish' )
    df.loc[ ( flag0 | flag1 | flag2 | flag3 ) , 'Lvl1'] = True

    flag1 = ( df[ 'qcheck_Profanity' ] > 0.75 )
    flag2 = ( df[ 'x01_2_Profanity'  ] > 0.75  )
    flag3 = ( df[ 'x01_3_Profanity'  ] > 0.75  )
    df.loc[ ( flag1 | flag2 | flag3 ) , 'Lvl2'] = True

    flag0 = ( df[ 'dups' ] )
    flag1 = ( df[ 'MrgLen' ] > 25 )
    df.loc[ ( flag0 & flag1 ) , 'Lvl3'] = True

    flag0 = ( df[ 'dups_rwise' ] )
    flag1 = ( df[ 'MrgLen' ] > 25 )
    df.loc[ ( flag0 & flag1 ) , 'Lvl4'] = True

    flag1 = ( df[ 'MrgLen' ] > 300 )
    #flag2 = ( df[ 'MrgLen' ] < 15 ) & ( df[ 'MrgLen' ] > 0) 
    df.loc[ ( flag1 ) , 'Lvl5'] = True

    flag1 = ( df[ 'Flag' ] )
    df.loc[ ( flag1 ) , 'Lvl6'] = True

    df = find_words(df)

    #flag1 = ( df[ 'MrgLen' ] < 15 )
    flag0 = ( df[ 'MrgLen' ] < 15 )
    flag1 = ( df[ 'MrgLen' ] > 0 )
    flag9 = ~( df[ 'Marker' ])
    #flag1 = ( df[ 'Lvl1' ] ) | ( df[ 'Lvl2' ] ) | ( df[ 'Lvl3' ] ) | ( df[ 'Lvl4' ] ) | ( df[ 'Lvl5' ] )  | ( df[ 'Lvl6' ] ) 
    df.loc[ (( flag0 ) & ( flag1 ) & (flag9) ) & ~((df ['Lvl1']) | (df ['Lvl2']) | (df ['Lvl3']) | (df ['Lvl4']) | (df ['Lvl5']) | (df ['Lvl6'])), 'Lvl7'] = True

    #df.loc[ ~( (df ['Lvl1']) | (df ['Lvl2']) | (df ['Lvl3']) | (df ['Lvl4']) | (df ['Lvl5']) | (df ['Lvl6']) | (df ['Lvl7'])  ) , 'Lvl8'] = True
    df.loc[ ~( (df ['Lvl1']) | (df ['Lvl2']) | (df ['Lvl3']) | (df ['Lvl4']) | (df ['Lvl5']) | (df ['Lvl6'])  ) | (df ['Lvl7']) , 'Lvl8'] = True

    df.loc[ (df['Lvl8']), 'QScore'] = 1
    df.loc[ ~(df['Lvl8']) & ( (df['Lvl3']) | (df['Lvl4']) ), 'QScore'] = 2
    df.loc[ (df['Lvl5']), 'QScore'] = 3
    #df.loc[ ~(df['Lvl8']) & ~(df['Lvl1']) , 'Quality_Score'] = 3

    df.loc[ (df['QScore'] == 2 ), 'QStatus'] = 'Dups - Across Question/Respondents'
    df.loc[ (df['QScore'] == 3 ), 'QStatus'] = 'AI or Generic Responses'
    df.loc[ (df['QScore'] == 1 ), 'QStatus'] = 'Valid Response'
    
    df['QScore_Rev']  = df['QScore']
    df['QStatus_Rev'] = df['QStatus']
    df = isAI(df)

    vars = ['idnr','QScore','QStatus','QScore_Rev','QStatus_Rev','qcheck','x01_2','x01_3','qcheck_en','x01_2_en','x01_3_en','qcheck_lang','x01_2_lang','x01_3_lang','qcheck_Flag','x01_2_Flag','x01_3_Flag','Flag','Quality_Metric','Lang_Flag','Lang_Combined','qcheck_Profanity','x01_2_Profanity','x01_3_Profanity','qcheck_en_Lbl','qcheck_en_LblScore','x01_2_en_Lbl','x01_2_en_LblScore','x01_3_en_Lbl','x01_3_en_LblScore','Mrg','dups','dups_rwise','Frequency','Lvl1','Lvl2','Lvl3','Lvl4','Lvl5','Lvl6','Lvl7','Lvl8']
 
    df.drop('keyword', axis=1, inplace=True)

    df[['qcheck_Profanity',	'x01_2_Profanity','x01_3_Profanity','qcheck_en_LblScore','x01_2_en_LblScore','x01_3_en_LblScore']] = df[['qcheck_Profanity',	'x01_2_Profanity','x01_3_Profanity','qcheck_en_LblScore','x01_2_en_LblScore','x01_3_en_LblScore']].round(5)

    df[vars].to_sql('keyword', conn, if_exists='replace', index=False)
    df[['idnr','QScore','QStatus','QScore_Rev','QStatus_Rev','qcheck','x01_2','x01_3','qcheck_en','x01_2_en','x01_3_en','Lvl1','Lvl2','Lvl3','Lvl4','Lvl5','Lvl6','Lvl7','Lvl8','qcheck_isAI','x01_2_isAI','x01_3_isAI']].to_excel(Xlsx_Output, sheet_name='df', index=False, startcol=0)
    Xlsx_Output = freq_all_cols_to_xlsx(df,Xlsx_Output,'Freq')
    df[vars].to_excel(Xlsx_Output, sheet_name='FullData', index=False, startcol=0)
    Xlsx_Output.close()


    highlight_xlsx(Xlsx_Output, outputfile, df[vars])

def highlight_xlsx(input,output,df):
    wb = xw.Book(input)
    ws  = wb.sheets["df"]
    ws2 = wb.sheets["FullData"]
    #ws2 = wb.sheets["df"]

    for index, row in df.iterrows():
        print( "Processing\t" + str(index) + ' of ' +  str(len(df.index)) + '\t[pid: ' + str(os.getpid()) + ']\t' + str(row['qcheck_en']) + '\t' + str(row['x01_2_en']) + '\t' + str(row['x01_3_en']) + '\t')
        if 4 == row['QScore'] and (row['qcheck_Flag'] or 'Gibberish' == row['qcheck_en_Lbl'] or (not pandas.isnull(row['qcheck_Profanity'] ) ) ) :
            ws.range((index+2, 1), (index+2, 1)).color = (255, 255, 0)
            ws.range((index+2, 6), (index+2, 6)).color = (255, 255, 0)
            ws2.range((index+2, 1), (index+2, 1)).color = (255, 255, 0)
            ws2.range((index+2, 6), (index+2, 6)).color = (255, 255, 0)
            ws.range((index+2, 6), (index+2, 6)).api.Font.Color = rgb_to_int((255, 0, 0))  # Red
            ws2.range((index+2, 6), (index+2, 6)).api.Font.Color = rgb_to_int((255, 0, 0))  # Red
        if 4 == row['QScore'] and (row['x01_2_Flag']  or 'Gibberish' == row['x01_2_en_Lbl']  or (not pandas.isnull(row['x01_2_Profanity'] ) ) ):
            ws.range((index+2, 1), (index+2, 1)).color = (255, 255, 0)
            ws.range((index+2, 7), (index+2, 7)).color = (255, 255, 0)
            ws2.range((index+2, 1), (index+2, 1)).color = (255, 255, 0)
            ws2.range((index+2, 7), (index+2, 7)).color = (255, 255, 0)
            ws.range((index+2, 7), (index+2, 7)).api.Font.Color = rgb_to_int((255, 0, 0))  # Red
            ws2.range((index+2, 7), (index+2, 7)).api.Font.Color = rgb_to_int((255, 0, 0))  # Red
        if 4 == row['QScore'] and (row['x01_3_Flag']  or 'Gibberish' == row['x01_3_en_Lbl']  or (not pandas.isnull(row['x01_3_Profanity'] ) ) ):
            ws.range((index+2, 1), (index+2, 1)).color = (255, 255, 0)
            ws.range((index+2, 8), (index+2, 8)).color = (255, 255, 0)
            ws2.range((index+2, 1), (index+2, 1)).color = (255, 255, 0)
            ws2.range((index+2, 8), (index+2, 8)).color = (255, 255, 0)
            #ws2.range((index+2, 1), (index+2, 1)).color = (218, 238, 243)
            #ws2.range((index+2, 3), (index+2, 3)).color = (220, 220, 220)
            ws.range((index+2, 8), (index+2, 8)).api.Font.Color = rgb_to_int((255, 0, 0))  # Red
            ws2.range((index+2, 8), (index+2, 8)).api.Font.Color = rgb_to_int((255, 0, 0))  # Red

        if 2 == row['QScore']:
            ws.range((index+2, 1), (index+2, 1)).color = (255, 255, 0)
            ws.range((index+2, 6), (index+2, 8)).color = (0, 176, 240)
            ws2.range((index+2, 1), (index+2, 1)).color = (255, 255, 0)
            ws2.range((index+2, 6), (index+2, 8)).color = (0, 176, 240)
            #ws.range((index+2, 1), (index+2, 1)).api.Font.Bold = True
            #ws.range((index+2, 6), (index+2, 8)).api.Font.Bold = True
            #ws2.range((index+2, 1), (index+2, 1)).api.Font.Bold = True
            #ws2.range((index+2, 6), (index+2, 8)).api.Font.Bold = True
            #ws.range((index+2, 1), (index+2, 1)).api.Font.Color = rgb_to_int((255, 0, 0))  # Red
            ws.range((index+2, 6), (index+2, 8)).api.Font.Color = rgb_to_int((255, 0, 0))  # Red
            #ws2.range((index+2, 1), (index+2, 1)).api.Font.Color = rgb_to_int((255, 0, 0))  # Red
            ws2.range((index+2, 6), (index+2, 8)).api.Font.Color = rgb_to_int((255, 0, 0))  # Red

        if 3 == row['QScore']:
            ws.range((index+2, 1), (index+2, 1)).color = (255, 255, 0)
            ws.range((index+2, 6), (index+2, 8)).color = (0, 176, 240)
            ws2.range((index+2, 1), (index+2, 1)).color = (255, 255, 0)
            ws2.range((index+2, 6), (index+2, 8)).color = (0, 176, 240)
            #ws2.range((index+2, 6), (index+2, 8)).color = (183, 222, 232)

    ws.range("C1").column_width = 20
    ws.range("D1").column_width = 15
    ws.range("E1").column_width = 20
    ws.range("F1").column_width = 20
    ws.range("G1").column_width = 20
    ws.range("H1").column_width = 20
    ws2.range("C1").column_width = 20
    ws2.range("E1").column_width = 20
    ws2.range("F1").column_width = 20
    ws2.range("G1").column_width = 20
    ws2.range("H1").column_width = 20
    wb.save( output )
    wb.close()
    pass

def isAI(df):
    for index, row in df.iterrows():
        print( "Processing\t" + str(index) + ' of ' +  str(len(df.index)) + '\t[pid: ' + str(os.getpid()) + ']\t' + str(row['qcheck_en']) + '\t' + str(row['x01_2_en']) + '\t' + str(row['x01_3_en']) + '\t')
        if (not pandas.isnull(row['qcheck'] ) ) and len(str(row['qcheck'])) > 25 :
            try:
                df.loc[ index,'qcheck_isAI' ] = detect_ai_text(str(row['qcheck']))
            except:
                pass
        if (not pandas.isnull(row['x01_2'] ) )  and len(str(row['x01_2'])) > 25 :
            try:
                df.loc[ index,'x01_2_isAI' ] = detect_ai_text(str(row['x01_2']))
            except:
                pass
        if (not pandas.isnull(row['x01_3'] ) )  and len(str(row['x01_3'])) > 25 :
            try:
                df.loc[ index,'x01_3_isAI' ] = detect_ai_text(str(row['x01_3']))
            except:
                pass                
    return df

def load_xlsx_sheet(file,wsheet1):
	log( "loading excel worksheets wsheet1)" )
	#web_kwrd1 = pandas.read_excel( file, sheet_name = wsheet1,skiprows=0,header=1)
	web_kwrd1 = pandas.read_excel( file, sheet_name = wsheet1)
	return web_kwrd1

def value_counts_to_df(df, col):
    df = pandas.DataFrame(df[col].value_counts(normalize=False, sort=True, ascending=False, bins=None,dropna=False))
    df.reset_index(inplace=True)
    df.columns = [col,'frequency']
    return df

def freq_all_cols_to_xlsx(df, XL, sh_name):
    t2 = df.dtypes.to_frame('dtypes').reset_index()
    t2.columns = ['col','dtype']
    t2.to_excel(XL, sheet_name=sh_name, index_label='indx', startcol=0)
    XL.sheets[ sh_name ].set_column(1, 2, 20)
    t3 = pandas.DataFrame(df.nunique(axis = 0, dropna = True))
    t3.to_excel(XL, sheet_name=sh_name, index_label='indx', startcol=4)

    for i, col in enumerate(df.columns, start=0):
        print("col_index:\t{0}\tTo Excel col:\t{1}\tCol Name:\t{2}\tCol Data Type:\t{3}".format(i,((i*3)+1),col,df[col].dtype))
        t2 = pandas.DataFrame(df[col].value_counts(normalize=False, sort=True, ascending=False, bins=None,dropna=False))
        if True:
            t2.reset_index(inplace=True)
            t2.columns = [col,'frequency']
            t2.to_excel(XL, sheet_name=sh_name, startcol=((i+1)*4+4))
            XL.sheets[ sh_name ].set_column(((i+1)*4+4)+1,((i+1)*4+4) + 2 , 20)
    return XL

def search_keyword( df ):
    world_lang      = ['en','es','fr','de','it','ja','ko','zh-CN','zh','zh-TW','ru','pt','nl','sv','ar','tr','el','pl','da','no','fi']
    world_lang_ne   = ['es','fr','de','it','ja','ko','zh-CN','zh','zh-TW','ru','pt','nl','sv','ar','tr','el','pl','da','no','fi']
    world_lang_good = ['en','es','fr','de','it']
    translator = Translator()
    print(df.columns)
    #Xlsx_Output  ['idnr', 'qcheck', 'x01_2', 'x01_3']
    log( "Search:\t working with verbatim" )
    pipe = pipeline("text-classification", "NCHS/SANDS")
    if True:
        df[ 'qcheck_en' ] = df[ 'qcheck' ]
        df[ 'x01_2_en' ]  = df[ 'x01_2' ]
        df[ 'x01_3_en' ]  = df[ 'x01_3' ]
        df[ 'qcheck_lang' ] = None
        df[ 'x01_2_lang' ] = None
        df[ 'x01_3_lang' ] = None
        df[ 'qcheck_Flag' ] = False
        df[ 'x01_2_Flag' ] = False
        df[ 'x01_3_Flag' ] = False
        df[ 'Flag' ] = False
        df[ 'Quality_Metric' ] = 0
        df[ 'Lang_Flag' ] = False
        df[ 'Lang_Combined' ] = None
        df[ 'qcheck_Profanity' ] = None
        df[ 'x01_2_Profanity' ] = None
        df[ 'x01_3_Profanity' ] = None
        df[ 'qcheck_en_Lbl'] = None
        df[ 'qcheck_en_LblScore'] = None
        df[ 'x01_2_en_Lbl'] = None
        df[ 'x01_2_en_LblScore'] = None
        df[ 'x01_3_en_Lbl'] = None
        df[ 'x01_3_en_LblScore'] = None
        df[ 'Mrg'] = None
        df[ 'dups'] = False
        df[ 'dups_rwise'] = False

        for index, row in df.iterrows():
            print( "Processing\t" + str(index) + ' of ' +  str(len(df.index)) + '\t[pid: ' + str(os.getpid()) + ']\t' + str(row['qcheck_en']) + '\t' + str(row['x01_2_en']) + '\t' + str(row['x01_3_en']) + '\t')
            
            my_lst = []
            txt      = str(row['qcheck']).strip()
            if not pandas.isnull(row['qcheck']) and len(txt) > 0:
                my_lst.append(txt)
                process_str(df,index,txt,'qcheck','qcheck_lang','qcheck_en','qcheck_Flag',translator,world_lang,world_lang_ne,world_lang_good)

            txt      = str(row['x01_2']).strip()
            if not pandas.isnull(row['x01_2']) and len(txt) > 0:
                my_lst.append(txt)
                process_str(df,index,txt,'x01_2','x01_2_lang','x01_2_en','x01_2_Flag',translator,world_lang,world_lang_ne,world_lang_good)
            
            txt      = str(row['x01_3']).strip()
            if not pandas.isnull(row['x01_3']) and len(txt) > 0:
                my_lst.append(txt)
                process_str(df,index,txt,'x01_3','x01_3_lang','x01_3_en','x01_3_Flag',translator,world_lang,world_lang_ne,world_lang_good)
            if len(my_lst) > 0:
                df.loc[index,'Mrg'] = ''.join(my_lst)
                if len(my_lst) == 2 and edit_distance(my_lst[0], my_lst[1]) <= 1:
                    df.loc[ index,'dups' ] = True    
                if len(my_lst) == 3 and ( edit_distance(my_lst[0], my_lst[1]) <= 1 or edit_distance(my_lst[0], my_lst[2]) <=1 or edit_distance(my_lst[1], my_lst[2]) <= 1):
                    df.loc[ index,'dups' ] = True    
            if  len(my_lst) > 1 and (len(my_lst) > len(set(my_lst))):
                df.loc[ index,'dups' ] = True
    #df['Flag'] = df[['qcheck_Flag','x01_2_Flag','x01_3_Flag']].any(axis=1)
    #df['Mrg'] = df['qcheck_en'].map(str) + df['x01_2_en'].map(str) + df['x01_3_en'].map(str)
    df.loc[ ( ( df['qcheck_Flag'] ) | ( df['x01_2_Flag'] ) | ( df['x01_3_Flag'] ) ),'Flag' ] = True

    return df

def process_str(df,indx,txt,col,col_lang,col_en,col_Flag,translator,world_lang,world_lang_ne,world_lang_good):
	pipe = pipeline("text-classification", "NCHS/SANDS")
	if (len(str(txt).strip()) == 0 ) or not re.search('[a-zA-Z]', str(txt)):
		df.loc[indx, col_Flag] = True
		df.loc[indx, 'Quality_Metric' ] = 2
	else:
		while True:
			try:
				detected_language = translator.detect(txt)
				translated        = translator.translate(txt, dest='en')
			except:
				continue
			else:
				break
		if str(detected_language.lang) in world_lang:
			df.loc[indx, col_lang] = detected_language.lang
		else:
			df.loc[indx, col_lang] = 'en'
		if str(detected_language.lang) in world_lang_ne:
			txt = translated.text
			df.loc[indx, col_en] = txt
		if str(detected_language.lang) not in world_lang_good:
			df.loc[indx, 'Lang_Flag' ] = True
			#df.loc[indx, 'Lang_Combined'] = col + '_' + str(df.loc[indx, 'Lang_Combined']) + '_' + str(detected_language.lang) + '_' + txt + '_' + str(world_lang_good) + '_'
			df.loc[indx, 'Lang_Combined'] = col + '_' + str(detected_language.lang) + '_'
		try:
			df.loc[indx, col+'_Profanity'] = predict_prob( [txt] )[0]
			df.loc[indx, col_Flag] = nonsense(txt)
			t2 = pipe(txt)[0]
			print(t2)
			lbl   = t2['label']
			score = t2['score']
			df.loc[indx, col_en+'_Lbl'] = lbl
			df.loc[indx, col_en+'_LblScore'] = score
		except:
			pass

def find_words(df):
    my_list = ["qcheck_en",
"Vanlife",
"Beach",
"I don't know",
"I don’t know",
"Away",
"MOUNTAINS",
"All inclusive",
"Dubai",
"The beach",
"Playa",
"Beautiful",
"In Senegal",
"Peacefully",
"Go to Acapulco",
"with family",
"Tropical",
"Dc",
"We had fun",
"In Hawaii",
"Na",
"Hawaii",
"Maldives",
"Italy",
"In Iceland",
"At the sea",
"Aruba",
"Sunny and warm",
"cruise",
"On an island",
"Relax at the seaside",
"Florida",
"Camping",
"Don't know",
"Warm beach",
"All in clusive",
"Trip to Greece",
"Visiting home",
"At my house",
"dont lnow",
"Wonderful",
"On a beach",
"Uk",
"African safari",
"Going to Paris",
"Cayman Islands",
"Myrtle Beach",
"Warm",
"On the beach",
"Sunny",
"Beach vacation",
"On the road",
"Under the sun",
"New york",
"Maybe Japan",
"Peaceful",
"Disney",
"By the beach",
"Las Vegas",
"To Hawaii",
"Sunset",
"I do not know",
"cuba",
"A beach side",
"PORTUGAL",
"Wellness vacation",
"Tuscany",
"Travel",
"At a casino",
"China",
"Bahamas",
"Peace of mind",
"Beaches",
"City trips",
"Mexico",
"Costa Rica",
"Sunny beaches",
"Disney land",
"A beach",
"In the countryside",
"Beach and food",
"At the mountain",
"in the mountains",
"Total relaxation",
"Restful",
"Japan",
"Healing",
"In Senegal",
"Nothing",
"idk",
"Idk",
"Relax",
"Plage",
"Relaxing"]
    #good_mrg_list = df['Mrg'].dropna().unique().tolist()
    df['Marker'] = False
    for txt in my_list:
        for index, row in df.iterrows():
            if not pandas.isnull(row['Mrg']) and (txt in str(row['Mrg'])):
                df.loc[index,'Marker'] = True
    return df

def detect_ai_text(text):
    # define the AI detection pipeline
    generator = pipeline('text-generation', model='gpt2', device=-1)
    # set a random seed for the model to get consistent results
    set_seed(42)
    # generate a sample of text using the pipeline
    generated_text = generator('', max_length=350, truncation=True, do_sample=True)[0]['generated_text']
    # tokenize the generated text and the input text
    gen_tokens = word_tokenize(generated_text)
    text_tokens = word_tokenize(text)
    # calculate the percentage of AI-related tokens in the input text
    ai_tokens = [t for t in text_tokens if t.lower() in [w.lower() for w in gen_tokens]]
    ai_percentage = len(ai_tokens) / len(text_tokens) * 100
    return ai_percentage

def log( msg ):
	print( datetime.datetime.now().isoformat() + "  " + msg )

if __name__ == "__main__":
    main()
