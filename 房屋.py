# -*- coding: utf-8 -*-
"""
Created on Tue Nov  4 13:21:03 2025

@author: USER
"""

import requests
import os
import shutil
import zipfile
import time
import pandas as pd

def real_estate_crawler(year, season):
    if year > 1000:
        year -= 1911

    res = requests.get(f"https://plvr.land.moi.gov.tw//DownloadSeason?season={year}S{season}&type=zip&fileName=lvr_landcsv.zip")
    fname = f"{year}{season}.zip"
    open(fname, 'wb').write(res.content)

    folder = f'real_estate{year}{season}'
    os.makedirs(folder, exist_ok=True)

    with zipfile.ZipFile(fname, 'r') as zip_ref:
        zip_ref.extractall(folder)

    time.sleep(10)
    
    for year in range(110, 115):  # 可改為當前年份+1
        for season in range(1, 5):
            real_estate_crawler(year, season)

    # 爬取即時資料
     new_data_crawler()
#%%    
import pyodbc

connection_string = (
    "DRIVER={ODBC Driver 17 for SQL Server};"
    "SERVER=LAPTOP-QPC0EFB2;"     # 改為你的主機名稱
    "DATABASE=tasker;"            # 改為你的資料庫名稱
    "UID=你的帳號;"
    "PWD=你的密碼;"
)

connection = pyodbc.connect(connection_string)
cursor = connection.cursor()     


cursor.execute("""
CREATE TABLE house_price (
    鄉鎮市區 varchar(255),
    交易標的 varchar(255),
    土地位置建物門牌 varchar(255),
    土地移轉總面積平方公尺 float,
    都市土地使用分區 varchar(255),
    非都市土地使用分區 varchar(255),
    非都市土地使用編定 varchar(255),
    交易年月日 varchar(20),
    交易筆棟數 varchar(255),
    移轉層次 varchar(255),
    總樓層數 varchar(255),
    建物型態 varchar(255),
    主要用途 varchar(255),
    主要建材 varchar(255),
    建築完成年月 varchar(20),
    建物移轉總面積平方公尺 float,
    建物現況格局_房 varchar(255),
    建物現況格局_廳 varchar(255),
    建物現況格局_衛 varchar(255),
    建物現況格局_隔間 varchar(20),
    有無管理組織 varchar(20),
    總價元 varchar(255),
    單價元平方公尺 varchar(255),
    車位類別 varchar(255),
    車位移轉總面積平方公尺 float,
    車位總價元 varchar(255),
    編號 varchar(255),
    不動產類別 varchar(10)
)
""")
connection.commit()


########   
path = os.getcwd()
all_files = os.listdir(os.getcwd())

for file in all_files:
    if 'real_estate' in file and '.ipynb' not in file and 'md' not in file:
        print('.............................................')
        print(path + '\\' +file)
        print('.............................................')
        for f in (os.listdir(path + '\\' +file)):
            if len(f) == 16 and '_c' not in f and 'schema' not in f:
                print(path + '\\' +file + '\\' +f)
                if 'now' in file: #若為即時檔案，檔案格式為xls
                    if '_a' in f:
                        df_new = pd.read_excel(path + '\\' +file + '\\' +f,sheet_name= '不動產買賣')
                        df_new = df_new[['鄉鎮市區', '交易標的', '土地位置建物門牌', '土地移轉總面積平方公尺', '都市土地使用分區', '非都市土地使用分區',
                                   '非都市土地使用編定', '交易年月日', '交易筆棟數', '移轉層次', '總樓層數', '建物型態', '主要用途', '主要建材',
                                   '建築完成年月', '建物移轉總面積平方公尺', '建物現況格局-房', '建物現況格局-廳', '建物現況格局-衛',
                                   '建物現況格局-隔間', '有無管理組織', '總價元', '單價元平方公尺', '車位類別', '車位移轉總面積平方公尺', '車位總價元','編號'
                                   ]]
                        df_new['不動產類別'] = '中古屋'
                    elif '_b' in f:
                        df_new = pd.read_excel(path + '\\' +file + '\\' +f,sheet_name= '預售屋買賣')
                        df_new = df_new[['鄉鎮市區', '交易標的', '土地位置建物門牌', '土地移轉總面積平方公尺', '都市土地使用分區', '非都市土地使用分區',
                                   '非都市土地使用編定', '交易年月日', '交易筆棟數', '移轉層次', '總樓層數', '建物型態', '主要用途', '主要建材',
                                   '建築完成年月', '建物移轉總面積平方公尺', '建物現況格局-房', '建物現況格局-廳', '建物現況格局-衛',
                                   '建物現況格局-隔間', '有無管理組織', '總價元', '單價元平方公尺', '車位類別', '車位移轉總面積平方公尺', '車位總價元','編號'
                                   ]]
                        df_new['不動產類別'] = '預售屋'
                else: 
                    df_new = pd.read_csv(path + '\\' +file + '\\' +f, on_bad_lines='skip', engine='python')
                    if '_a'  in f:
                        df_new = df_new[['鄉鎮市區', '交易標的', '土地位置建物門牌', '土地移轉總面積平方公尺', '都市土地使用分區', '非都市土地使用分區',
                                   '非都市土地使用編定', '交易年月日', '交易筆棟數', '移轉層次', '總樓層數', '建物型態', '主要用途', '主要建材',
                                   '建築完成年月', '建物移轉總面積平方公尺', '建物現況格局-房', '建物現況格局-廳', '建物現況格局-衛',
                                   '建物現況格局-隔間', '有無管理組織', '總價元', '單價元平方公尺', '車位類別', '車位移轉總面積平方公尺', '車位總價元','編號'
                                   ]]
                        df_new['不動產類別'] = '中古屋'
                    elif '_b'  in f:
                        df_new = df_new[['鄉鎮市區', '交易標的', '土地位置建物門牌', '土地移轉總面積平方公尺', '都市土地使用分區', '非都市土地使用分區',
                                   '非都市土地使用編定', '交易年月日', '交易筆棟數', '移轉層次', '總樓層數', '建物型態', '主要用途', '主要建材',
                                   '建築完成年月', '建物移轉總面積平方公尺', '建物現況格局-房', '建物現況格局-廳', '建物現況格局-衛',
                                   '建物現況格局-隔間', '有無管理組織', '總價元', '單價元平方公尺', '車位類別', '車位移轉總面積平方公尺', '車位總價元','編號'
                                   ]]
                        df_new['不動產類別'] = '預售屋'
                df_new = df_new.drop(index=0)
                #df = pd.concat([df,df_new])

                #更改欄位名稱與sql一致(sql不能使用-，改為_)
                df_new.columns = ['鄉鎮市區', '交易標的', '土地位置建物門牌', '土地移轉總面積平方公尺', '都市土地使用分區', '非都市土地使用分區',
                       '非都市土地使用編定', '交易年月日', '交易筆棟數', '移轉層次', '總樓層數', '建物型態', '主要用途', '主要建材',
                       '建築完成年月', '建物移轉總面積平方公尺', '建物現況格局_房', '建物現況格局_廳', '建物現況格局_衛',
                       '建物現況格局_隔間', '有無管理組織', '總價元', '單價元平方公尺', '車位類別', '車位移轉總面積平方公尺', '車位總價元',
                       '編號','不動產類別']

                # 將所有的字串類型欄位中的字符長度限制為50
                df_new = df_new.applymap(lambda x: x[:50] if isinstance(x, str) else x)

                #寫入sql

                # 計算程式開始的時間
                start_time = time.time()

                df_new.to_sql('house_price', con=engine, if_exists='append', index=False)

                # 計算程式結束的時間
                end_time = time.time()

                # 計算總執行時間（以秒為單位）
                execution_time = end_time - start_time
                print(f"程式執行時間: {execution_time} 秒")     