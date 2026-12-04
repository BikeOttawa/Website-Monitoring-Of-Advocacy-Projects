import json
def SaveFile(Filename, Data):
  File = open(Filename, "w")
  File.write(Data)
  File.close()

def SaveFileAppend(Filename, Data):
  File = open(Filename, "a")
  File.write(Data + '\n')
  File.close()

def OpenFile(Filename):
  try:
    File = open(Filename, "r")
  except:
    return 'failure'
  Data = File.read()
  File.close()
  return Data

def SaveFileAsJson(Filename, Data):
  JsonData = json.dumps(Data)
  SaveFile(Filename, JsonData)
  
def OpenFileAsJson(Filename):
  Data = OpenFile(Filename)
  return json.loads(Data)
