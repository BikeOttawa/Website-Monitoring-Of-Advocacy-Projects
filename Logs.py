import LoadSaveFiles as LSF
import datetime

def Log(Message):
  LSF.SaveFileAppend("Log.txt", datetime.datetime.now().strftime("%Y_%m_%d %H:%M:%S")+": " + Message)