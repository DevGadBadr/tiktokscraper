# Script By Gad Badr For Functions That is imported in main.py 

from selenium.webdriver.common.by import By
from selenium.common.exceptions import  NoSuchElementException
import time
from selenium.webdriver.chrome.webdriver import WebDriver
import csv
import json 
import os
import psycopg2
from dotenv import load_dotenv
from psycopg2.extensions import connection as ConnectionType

load_dotenv()

def connectDataBase():
    
    connection = psycopg2.connect(
                    host= os.getenv('DB_HOST'),
                    dbname= os.getenv('DB_NAME'),
                    user= os.getenv('DB_USER'),
                    password= os.getenv('DB_PASSWORD'),
                    port= os.getenv('DB_PORT')
                )
    connection.autocommit = False
    return connection

def readTotal():
    
    connection = connectDataBase()
    cursor = connection.cursor()
    cursor.execute("select id from tiktokscraper") 
    allRowsIds = cursor.fetchall()
    total = len(allRowsIds)
    
    with open('messages.json','r') as f:
        data = json.load(f)
    f.close()
    data['total'] = str(total)
    with open('messages.json','w') as f:
        json.dump(data,f)
    f.close()
    
    print(f'Got All From Database which is {total}')
    connection.close()
    
    return total

def scrape_tiktok_data(driver:WebDriver,connection:ConnectionType,total):
    
    cursor = connection.cursor()
    cursor.execute('BEGIN;')
    cursor.execute('''
        SELECT id FROM tiktokscraper
        WHERE takenflag = FALSE 
        LIMIT 10
        FOR UPDATE SKIP LOCKED;
    ''')
    
    selected_rows = cursor.fetchall()
    if not selected_rows:
        print('Finished')
        
    while selected_rows:
        
        cursor.execute('BEGIN;')
        cursor.execute('''
            SELECT id FROM tiktokscraper
            WHERE takenflag = FALSE 
            LIMIT 10
            FOR UPDATE SKIP LOCKED;
        ''')
        
        selected_rows = cursor.fetchall()
        
        print(str(selected_rows) + ' with driver '+ str(driver))
        
        if not selected_rows:
            print('No rows available for processing.')
            cursor.execute('COMMIT;')
            exit()
        
        
        selected_ids = [row[0] for row in selected_rows]
        cursor.execute('''
            UPDATE tiktokscraper
            SET takenflag = TRUE
            WHERE id IN %s;
        ''', (tuple(selected_ids),))

        cursor.execute('COMMIT;')
        
        for row in selected_rows:
            
            cursor.execute('select status from tiktokscraper where id=%s',(row,))
            doneStatus = cursor.fetchall()[0][0]
            cursor.execute('select tag from tiktokscraper where id=%s',(row,))
            tagStatus = cursor.fetchall()[0][0]

            print(f'row {row[0]}: doneStatus {doneStatus}, tagStatus: {tagStatus}')
            
            if doneStatus and tagStatus:
                continue
            
            if doneStatus:
                if 'unavailable' in doneStatus:
                    continue
                
            cursor.execute('select url from tiktokscraper where id=%s',(row,))
            url = cursor.fetchall()[0][0]
            
            cursor.execute('select timestamp from tiktokscraper where id=%s',(row,))
            timestamp = cursor.fetchall()[0][0]
            timestamp = timestamp.strftime('%Y-%m-%d %H:%M:%S')
            
            print(f'URL From Row {row}: '+url)
            driver.get(url)
            counter = 0
            time.sleep(0.5)
            username = ''
            unavailable = False
            unavailableCountry = False
            tagsList = ["Paid partnership","Promoted Music","Promotional content","Sponsored Content"]
            
            while not username:
                print(f'Trial {counter} on username')
                try:
                    username = driver.find_element(By.XPATH,'//*[@id="main-content-video_detail"]/div/div[2]/div/div[1]/div[2]/div[1]/div/a[2]/span[1]').text
                except NoSuchElementException:
                    print("Username element not found.")
                    pass
                except Exception as e:
                    print(f"Unexpected error: {e}")
                    break
                
                if not username:
                    print('Username is null')
                    waitFor(driver,'Username')
                    # passLogin(driver)
                    driver.save_screenshot('error.png')
                    print('passed WaitFor')
                    try:
                        if driver.find_element(By.XPATH,'//*[@id="main-content-video_detail"]/div/div/p[1]').text in ['Video currently unavailable','This account is private','Page not available'] :
                            unavailable = True
                            break
                    except:
                        pass
                    
                    try:
                        if driver.find_element(By.XPATH,'//*[@id="main-content-video_detail"]/div/div/p[1]').text in ['Video isn’t available']:
                            unavailableCountry = True
                            break
                    except:
                        pass
                    
                    print(counter)
                    counter+=1
                    if counter >=10:
                        break
                    
                else:
                    print('Got Username '+username)
                    
            if unavailable:
                with open('output.csv', mode='a', newline='', encoding='utf-8') as file:
                    writer = csv.writer(file)
                    
                    # Data to append
                    data_to_append = [
                        [timestamp,url,'Video Unavailable','Video Unavailable','Video Unavailable'],
                    ]
                    
                    # Append the new data to the file
                    writer.writerows(data_to_append)   
                print(timestamp,'\n',url,'\nVideo Unavailable\n---')
                label = 'Video currently unavailable'
                cursor.execute('update tiktokscraper set status=%s where id=%s',(label,row))
                connection.commit()
                print(f'Updated Video currently unavailable in DB row {row}')
                sendstatus(timestamp)
                sendstatus(url)
                sendstatus('Video Unavailable')
                sendstatus('---')
            
            elif unavailableCountry:
                with open('output.csv', mode='a', newline='', encoding='utf-8') as file:
                    writer = csv.writer(file)
                    
                    # Data to append
                    data_to_append = [
                        [timestamp,url,'Video Unavailable Country','Video Unavailable Country','Video Unavailable Country'],
                    ]
                    
                    # Append the new data to the file
                    writer.writerows(data_to_append)   
                print(timestamp,'\n',url,'\nVideo Unavailable Country\n---')
                label = 'Video currently unavailable'
                cursor.execute('update tiktokscraper set status=%s where id=%s',(label,row))
                connection.commit()
                sendstatus(timestamp)
                sendstatus(url)
                sendstatus('Video Unavailable Country')
                sendstatus('---')
            
            elif not tagStatus and doneStatus == 'Done':
                
                driver.save_screenshot('photo.png')
                videoSections = []
                while True:
                    try:
                        time.sleep(0.5)
                        videoSections = driver.execute_script('return arguments[0].children',driver.find_element(By.XPATH,'//*[@id="main-content-video_detail"]/div/div[2]/div/div[1]/div[2]/div[2]'))
                        goout = False
                        for item in videoSections:
                            if item.text:
                                goout = True
                                break
                        if goout:
                            break
                        else:
                            waitFor(driver,'Video Sections')
                    except:
                        time.sleep(2)
                        waitFor(driver,'Video Sections')
                        
                video_tag = 'sometag'
                for videosection in videoSections:
                    if any(term in videosection.text for term in tagsList):
                        video_tag = videosection.text
            
                            # Print for debugging
                print(f"Scraped Tag Only {url}")
                print(f"Tag: {video_tag}")
                print(f"{row[0]-1}/{47710}")
                print("---")
                
                # sendstatus(f"Scraped Tag Only {url}")
                # sendstatus(f"Tag: {video_tag}")
                # sendstatus(f"---")
                
                # with open('messages.json','r') as f:
                #     data = json.load(f)
                # f.close()
                # data['doneCount'] = str(row-1)                 
                # with open('messages.json','w') as f:
                #     fcntl.flock(f, fcntl.LOCK_EX)
                #     try:
                #         json.dump(data,f)
                #     finally:
                #         fcntl.flock(f, fcntl.LOCK_UN)
                # f.close()
                
                cursor.execute('update tiktokscraper set tag=%s where id=%s',(video_tag,row))
                connection.commit()
                print(f'Updated tag in DB row {row}')
            
            else:
                
                nickname = '' 
                while not nickname:
                    try: 
                        nickname = driver.find_element(By.XPATH,'//*[@id="main-content-video_detail"]/div/div[2]/div/div[1]/div[2]/div[1]/div/a[2]/span[2]/span[1]').text
                    except NoSuchElementException:
                        pass
                    if not nickname:
                        waitFor(driver,'Nickname')
                        counter+=1
                        if counter >=10:
                            nickname = 'Badquality'
            
                video_desc = ''
                while not video_desc:
                    try:
                        video_desc = driver.find_element(By.XPATH,'//*[@id="main-content-video_detail"]/div/div[2]/div/div[1]/div[2]/div[2]/div[1]/div/h1').text
                    except NoSuchElementException:
                        pass
                    if not video_desc:
                        waitFor(driver,'Video Description')
                        counter+=1
                        if counter >=10:
                            video_desc = ' '
                            print('No Description')
                
                            
                videoSections = []
                while True:
                    try:
                        time.sleep(0.5)
                        videoSections = driver.execute_script('return arguments[0].children',driver.find_element(By.XPATH,'//*[@id="main-content-video_detail"]/div/div[2]/div/div[1]/div[2]/div[2]'))
                        goout = False
                        for item in videoSections:
                            if item.text:
                                goout = True
                                break
                        if goout:
                            break
                        else:
                            try:
                                driver.find_element(By.XPATH,'//*[@id=":r2:"]/div/div[1]/div/button').click()
                            except:
                                pass
                    except:
                        time.sleep(1)
                        
                video_tag = 'sometag'
                for videosection in videoSections:
                    if any(term in videosection.text for term in tagsList):
                        video_tag = videosection.text            
                                    
                with open('output.csv', mode='a', newline='', encoding='utf-8') as file:
                    writer = csv.writer(file)
                    
                    # Data to append
                    data_to_append = [
                        [timestamp,url,username,nickname,video_desc,video_tag],
                    ]
                    
                    # Append the new data to the file
                    writer.writerows(data_to_append)           
                                        
                                        
                # Print for debugging
                print(f"Scraped {url}")
                print(f"Username: {username}")
                print(f"Video Description: {video_desc}")
                print(f"Nickname: {nickname}")   
                print(f"Tag: {video_tag}")    
                print(f"{row}/{total}")
                print("---")
                
                # sendstatus(f"Scraped {url}")
                # sendstatus(f"Username: {username}")
                # sendstatus(f"Video Description: {video_desc}")
                # sendstatus(f"Nickname: {nickname}")
                # sendstatus(f"Tag: {video_tag}")
                # sendstatus(f"---")
                
                # with open('messages.json','r') as f:
                #     data = json.load(f)
                # f.close()
                

                # data['doneCount'] = str(row)                 
                # with open('messages.json','w') as f:
                #     fcntl.flock(f, fcntl.LOCK_EX)
                #     try:
                #         json.dump(data,f)
                #     finally:
                #         fcntl.flock(f, fcntl.LOCK_UN)
                # f.close()
                
                while True:
                    try:
                        updateQuery = """
                        UPDATE tiktokscraper
                        SET username = %s, nickname = %s, video_description = %s, status = %s, tag = %s
                        WHERE id = %s
                        """
                        values = (username, nickname, video_desc, 'Done', video_tag, row)
                        cursor.execute(updateQuery, values)
                        connection.commit()
                        print(f"Row with id {row} updated successfully in database")
                        break
                    except Exception as e:
                        time.sleep(1)
                        connection = connectDataBase() # Rollback in case of error
                        cursor = connection.cursor()
                        print(f"Error: {e}")
                    
            with open('messages.json','r') as f:
                data = json.load(f)
            data['lastrow']=row
            with open('messages.json','w') as f:
                json.dump(data,f)
    
def waitFor(driver:WebDriver,waitfor=''):
    
    time.sleep(1)
    print('In Waiting For Function')
    
    try:
        ele = driver.find_element(By.XPATH,'//*[@id="verify-bar-close"]')
        ele.click()
        print('Clicked')
    except:
        
        try:
            ele = driver.find_element(By.XPATH,'//*[@id=":r2:"]/div/div[1]/div/button')
            ele.click()
        except:
            pass
        
        try:
            ele = driver.find_element(By.XPATH,'//*[@id=":rb:"]/div/div[1]/div/button')
            ele.click() 
        except:
            pass 
        try:
            ele = driver.find_element(By.XPATH,'//*[@id="captcha_close_button"]/div/div/svg')
            ele.click() 
        except:
            pass
        try:
            ele = driver.find_element(By.XPATH,'//*[@id="captcha_close_button"]')
            ele.click() 
        except:
            pass
        
        print(f'Waiting to Get {waitfor}')
    
    print('Out of WaitFor')
        
        
def sendstatus(msg):
    
    with open('messages.json','r') as f:
        data = json.load(f)
    f.close()
    messages = data['messages']
    
    # messages.append(msg)
    # data['messages'] = messages
    # with open('messages.json','w') as f:
    #     fcntl.flock(f, fcntl.LOCK_EX)
    #     try:
    #         json.dump(data,f)
    #     finally:
    #         fcntl.flock(f, fcntl.LOCK_UN)
            
    # f.close()
    
    
def passLogin(driver:WebDriver):
    
    time.sleep(1)
    try:
        ele = driver.find_element(By.XPATH,'//*[@id="loginContainer"]/div/div[2]/div/div[2]')
        ele.click()
        
    except:
        try:
            driver.refresh()
            time.sleep(2)
        except:
            pass
        print(f'Clicking Continue without LogIn')
        
        
def LogInTikTok(driver:WebDriver):
    driver.get('https://www.tiktok.com/login/phone-or-email/email')
    
    time.sleep(1)
    counter=0
    while True:
        try:
            ele = driver.find_element(By.XPATH,'//*[@id="loginContainer"]/div[1]/form/div[1]/input')
            ele.click()
            ele.send_keys('munday.george@gmail.com')
            time.sleep(0.4)
            ele = driver.find_element(By.XPATH,'//*[@id="loginContainer"]/div[1]/form/div[2]/div/input')
            ele.send_keys('Georgemunday9!')
            ele = driver.find_element(By.XPATH,'//*[@id="loginContainer"]/div[1]/form/button')
            ele.click()
            time.sleep(6)
            counter = 0
            while True:
                try:
                    ele = driver.find_element(By.XPATH,'//*[@id="header-more-menu-icon"]')
                    break
                except:
                    time.sleep(1)
                    counter+=1
                    if counter>=15:
                        break
                    try:
                        driver.current_url
                    except:
                        break
            break
        except:
            time.sleep(2)
            counter+=1
            print(f'Something Bad Cant Log In {counter}')
            if counter>=15:
                break
            try:
                driver.current_url
            except:
                break
            
            
            