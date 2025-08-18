from flask import Flask,send_file
import psycopg2
import os
import openpyxl
from datetime import datetime
app = Flask(__name__)


def connectDataBase():
    connection = psycopg2.connect(
                    host= os.getenv('DB_HOST'),
                    dbname= os.getenv('DB_NAME'),
                    user= os.getenv('DB_USER'),
                    password= os.getenv('DB_PASSWORD'),
                    port= os.getenv('DB_PORT')
                )
    return connection

@app.route('/')
def home():
    print('Click Recieved')
    return "Home"

@app.route('/generatexceltiktok')
def generateExcel():
    print('Click Recieved')
    connection = connectDataBase()
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM tiktokscraper") 
    data = cursor.fetchall()
    sorted_data = sorted(data, key=lambda x: x[0])
    excelFile = openpyxl.load_workbook('trackerTemplate.xlsx')
    excelSheet = excelFile['Sheet1']
    for row in sorted_data:

        excelSheet[f"A{row[0]+1}"] = row[1].strftime('%Y-%m-%d %H:%M:%S')
        excelSheet[f"B{row[0]+1}"] = row[2]
        excelSheet[f"C{row[0]+1}"] = row[3]
        excelSheet[f"E{row[0]+1}"] = row[5]
        excelSheet[f"D{row[0]+1}"] = row[4]
        excelSheet[f"F{row[0]+1}"] = row[6]
        excelSheet[f"G{row[0]+1}"] = row[7]
    excelFile.save('tracker.xlsx')
    return send_file('tracker.xlsx', as_attachment=True, download_name='tiktok_data.xlsx', mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    
    

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001, ssl_context=('../../SSL/devgadbadr.com.crt', '../../SSL/devgadbadr.com_key.txt'))