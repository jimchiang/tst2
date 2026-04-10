import streamlit as st
import numpy as np
import pandas as pd
import sqlite3, random

cnx = sqlite3.connect('../OutputData/hackfest24.sqlite')

def db_work(id,score,status):
    cnx = sqlite3.connect('../OutputData/hackfest24.sqlite')
    cursor = cnx.cursor() 
    sql_update_QScore_Rev   = "UPDATE keyword SET QScore_Rev  = '{1}' WHERE idnr = '{0}';".format(str(id),str(score))
    sql_update_QStatus_Rev  = "UPDATE keyword SET QStatus_Rev = '{1}' WHERE idnr = '{0}';".format(str(id),str(status) )
    cursor.execute(sql_update_QScore_Rev)
    cursor.execute(sql_update_QStatus_Rev)
    #cursor.execute('''UPDATE EMPLOYEE SET INCOME = 5000 WHERE Age<25;''') 
    #print(sql_update_QScore_Rev)
    #print(sql_update_QStatus_Rev)
    cnx.commit() 
    cnx.close() 

df = pd.DataFrame(
    {
        "Animal": ["Lion", "Elephant", "Giraffe", "Monkey", "Zebra"],
        "Habitat": ["Savanna", "Forest", "Savanna", "Forest", "Savanna"],
        "Lifespan (years)": [15, 60, 25, 20, 25],
        "Average weight (kg)": [190, 5000, 800, 10, 350],
    }
)

df = pd.read_sql_query("SELECT * FROM keyword", cnx)

def dataframe_with_selections(df):
    df_with_selections = df.copy()
    df_with_selections.insert(0, "Select", False)

    # Get dataframe row-selections from user with st.data_editor
    edited_df = st.data_editor(
        df_with_selections,
        hide_index=True,
        column_config={"Select": st.column_config.CheckboxColumn(required=True)},
        disabled=df.columns,
    )

    # Filter the dataframe using the temporary column, then drop the column
    selected_rows = edited_df[edited_df.Select]
    print(selected_rows)
    print(edited_df)
    return selected_rows.drop('Select', axis=1)


selection = dataframe_with_selections(df)
print(selection.head(5))
print(selection)
st.write("Your selection:")
st.write(selection)


col1, buff, col2 = st.columns([2,1,2])

def fav1random(fav__1):
    convert1 = list(fav__1.split(' '))
    random1 = random.choice(convert1)
    if 'random1' not in st.session_state:
        st.session_state.random1 = random1
    elif 'random1' in st.session_state:
        st.session_state.random1 = random1
    return random1
    
def fav2random(fav__2):
    convert2 = list(fav__2.split(' '))
    random2 = random.choice(convert2)
    if 'random2' not in st.session_state:
        st.session_state.random1 = random2
    elif 'random2' in st.session_state:
        st.session_state.random2 = random2
    return random2

with col1:
    fav__1 = st.text_input('Fav1:', key='fav1')
    sub1 = st.button("Submit", key='rand1')
    if sub1:
        random1 = fav1random(fav__1)
        st.write('Favorite:', fav__1)
        st.write('fav_txt:', random1)
        if len(selection) != 0:
            selection_id = df['idnr'].dropna().unique().tolist()
            if len(selection_id) != 0:
                for txt in selection_id:
                    db_work(txt,1,"Valid Response")

with col2:
    fav__2 = st.text_input('Fav2:', key='fav2')
    sub2 = st.button("Submit", key='rand2')
    if sub2:
        random2 = fav2random(fav__2)
        st.write('Favorite:', fav__2)
        st.write('fav_txt:', random2)

