import threading
import time

def longfuntion(task):
    time.sleep(3)
    print(f'task {task} finished')
    
    
threads = []
for n in range(3):
    task = n
    # longfuntion(task)
    thread = threading.Thread(target=longfuntion,args=(task,))
    thread.start()
    threads.append(thread)
    
for thread in threads:
    thread.join()