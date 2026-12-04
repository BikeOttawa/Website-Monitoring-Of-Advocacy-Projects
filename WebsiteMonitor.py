import requests
import difflib
from bs4 import BeautifulSoup as bs
import datetime
from WebsiteDict import UrlDict
import os
import json
import time
from ConvertBurpRequest import CreateWebRequestDict
import subprocess
import urllib3
import copy
from Logs import Log

#To disable warnings when using the proxy.
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

BaseRequestString = """GET /en/city-hall/public-engagement/public-engagement-project-search/old-railway-rideau-river-pedestrian-bridge-renewal-environmental-assessment-ea-study HTTP/1.1
Host: ottawa.ca
User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:149.0) Gecko/20100101 Firefox/149.0
Accept: text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8
Accept-Language: en-US,en;q=0.5
Upgrade-Insecure-Requests: 1
Sec-Fetch-Dest: document
Sec-Fetch-Mode: navigate
Sec-Fetch-Site: none
Priority: u=0, i
Connection: keep-alive

"""


##With this program I get the following error when the https proxy is
##'https://127.0.0.1:8080'. ValueError: check_hostname requires server_hostname
##I believe this is because burp is an HTTP proxy not an HTTPS. So if i change it
##to 'http://127.0.0.1:8080' that error goes away and I get a self-signed cert
##error. Which i expect and can handle with verify

##I must use verify=False because if I use burp.crt it will still fail becuase
##it doesnot have the rest of the certs for the final destination website
##(I am assuming this). Would need to test to confirm by either creating a cert bundle
##that includes all the connections in the change or adding burp.cert to the cert bundle
##use by requests which is certifi. https://certifiio.readthedocs.io/en/latest/
proxies = {
	'http': 'http://127.0.0.1:8080',
	'https': 'http://127.0.0.1:8080'
	}
UseProxy = False

#To get only specific sections of a webpage
#https://stackoverflow.com/questions/73710535/how-to-scrape-specified-div-tag-from-html-code-using-pandas
#Beautiful Soup Documentation
#https://www.crummy.com/software/BeautifulSoup/bs4/doc/#kwargs

def DirectoryCreation(DirectoryList):
    for Directory in DirectoryList:
      if os.path.isdir(Directory) == False:
        os.mkdir(Directory)

def OpenDataFile(Filename):
  try: 
    File = open("./WebsiteData/"+Filename, 'r', encoding="utf-8")
  except:
    print(f"{Filename} doesn't exist")
    return 'NotFound'
  FileData = File.read()
  File.close()
  return FileData

def SaveFile(Filename, Data):
  File = open("./WebsiteData/"+Filename, 'w', encoding="utf-8")
  File.write(Data)
  File.close()

def OpenDictFile(Filename):
  try:
    File = open("./Data/" + Filename, 'r')
  except:
    return 'NotFound'
  
  FileData = File.read()
  File.close()
  return json.loads(FileData)

def SaveDictFile(Filename, Dict):
  Data = json.dumps(Dict)
  File = open("./Data/" + Filename, 'w')
  File.write(Data)
  File.close()

def SaveHtmlFile(Filename, Data):
  File = open("./Log/"+Filename, 'w', encoding="utf-8")
  File.write(Data)
  File.close()

def WebsiteRequest(Url, WebRequestDict):
  if UseProxy == True:
    #To use with burpsuite
    Req = requests.get(Url, headers=WebRequestDict['Headers'], proxies=proxies, verify=False)
  else:
    Req = requests.get(Url, headers=WebRequestDict['Headers'])
  data = Req.text
  return(data)

def DiffAndSave(OldData, NewData, FilePathAndName):
  Differ = difflib.Differ()
  Output = list(Differ.compare(OldData.splitlines(keepends=True), NewData.splitlines(keepends=True)))
  FullFilePathAndName = FilePathAndName + ' ' + datetime.datetime.now().strftime("%Y_%m_%d %H%M")
  File = open(FullFilePathAndName, 'w', encoding="utf-8")
  File.writelines(Output)
  File.close()
  return FullFilePathAndName

def PullParargraphHtmlData(HtmlData, HtmlClass=False):
  #print(HtmlData)
  if HtmlClass == False:
    ParagraphComparisonHtmlDataList = HtmlData.find_all('p')
    AnchorComparisonHtmlDataList = HtmlData.find_all('a')
  else:
    try:
      ParagraphComparisonHtmlDataList = HtmlData.find(class_=HtmlClass).find_all('p')
      AnchorComparisonHtmlDataList = HtmlData.find(class_=HtmlClass).find_all('a')
    except:
      return "None"

  TagFound=False
  if AnchorComparisonHtmlDataList == []:
    ComparisonHtmlDataList = list(ParagraphComparisonHtmlDataList)
  else:
    ComparisonHtmlDataList = list(ParagraphComparisonHtmlDataList)
    #Remove <a> tags from the Anchor list that already appear in the ParagraphList
    TempAnchorComparisonHtmlDataList = list(AnchorComparisonHtmlDataList)
    for ATag in AnchorComparisonHtmlDataList:
      for PTag in ParagraphComparisonHtmlDataList:
        if ATag in PTag:
          TempAnchorComparisonHtmlDataList.remove(ATag)
          TagFound = True
          break
      if TagFound == True:
        TagFound = False
        continue
    
    #Merge the paragraph and anchor tag list
    ComparisonHtmlDataList += TempAnchorComparisonHtmlDataList
  
  #Convert the lists to one string
  ComparisonHtmlDataString = ''
  for Line in ComparisonHtmlDataList:
    ComparisonHtmlDataString += str(Line) + '\n'
  return ComparisonHtmlDataString



def GetWebsiteData(Url, InnerParagraphSearch, WebRequestDict, HtmlClass, ProjectName):
  global UseProxy
  #Get Website Data
  AllWebsiteData = WebsiteRequest(Url, WebRequestDict)
  HtmlData = bs(AllWebsiteData, 'html.parser')
  #Pull required Data
  if InnerParagraphSearch == True:
    #print(ProjectName)
    ComparisonHtmlData = PullParargraphHtmlData(HtmlData, HtmlClass)
  else:
    ComparisonHtmlData = str(HtmlData.find(class_=HtmlClass))

  if ComparisonHtmlData == "None":
      print(f"{ProjectName} comparison class could not be found \n")
      ProxyModeDecision = input('Do you want to change to proxy mode? (Y/N)')
      if ProxyModeDecision == 'Y':
        UseProxy = True
        ComparisonHtmlData, AllWebsiteData, HtmlData = GetWebsiteData(Url, InnerParagraphSearch, WebRequestDict, HtmlClass, ProjectName)
        
  return ComparisonHtmlData, AllWebsiteData, HtmlData



def Main():
  #Create Required Directories
  DirectoryList = [
    "./WebsiteData",
    "./FullWebsiteDiff",
    "./Data",
    "./Diff",
    "./OldDiff",
	"./Log"
  ]
  DirectoryCreation(DirectoryList)

  #Get Required headers
  TemplateWebRequestDict = CreateWebRequestDict(BaseRequestString)
  #Remove host header, because sites will use a different one.
  TemplateWebRequestDict['Headers'].pop('Host')

  DiffFilenamesDict = OpenDictFile('DiffFilenamesDict')
  if DiffFilenamesDict == 'NotFound':
    DiffFilenamesDict = {}

  #First request for ottawa.ca
  OttawaCaFirstRequest = True 

  for ProjectName in UrlDict:
    Log(f"Checking {ProjectName}")
    Url = UrlDict[ProjectName]['Url']
    HtmlClass = UrlDict[ProjectName]['Class']

    #Reset the dictinary for each request
    #copy.deepcopy is the only way to create a brand new copy of nested dictionaries
    WebRequestDict = copy.deepcopy(TemplateWebRequestDict)
    if 'https://ottawa.ca/' in Url:
      #Get the cookie to use for all the other requests
      if OttawaCaFirstRequest == True:
        subprocess.run(["C:\\Program Files\\Mozilla Firefox\\firefox.exe", '-private-window', Url])
        RequiredCookie = input('What is the cookie? ')
        print(RequiredCookie)
        OttawaCaFirstRequest = False
      WebRequestDict['Headers']['Cookie'] = RequiredCookie

    try:
      InnerParagraphSearch = UrlDict[ProjectName]['InnerParagraphSearch']
    except:
      InnerParagraphSearch = False
    #Pull saved data
    ComparisonFileData = OpenDataFile(ProjectName)
    WebsiteFileData = OpenDataFile(ProjectName + ' Website')

    ComparisonHtmlData, AllWebsiteData, HtmlData = GetWebsiteData(Url, InnerParagraphSearch, WebRequestDict, HtmlClass, ProjectName)
    #Save HTML in log folder to review, always overwrite.
    SaveHtmlFile(ProjectName, str(HtmlData))

    if ComparisonHtmlData == "None":
      print(f"{ProjectName} comparison class could not be found \n")
      continue
    #If file doesn't exist, save data to file.
    if ComparisonFileData == 'NotFound':
      SaveFile(ProjectName, ComparisonHtmlData)
      SaveFile(ProjectName + ' Website', AllWebsiteData)
      if InnerParagraphSearch != True:
        ComparisonParagraphHtmlData = PullParargraphHtmlData(HtmlData)
        SaveFile(ProjectName + ' Paragraph', ComparisonParagraphHtmlData)
      print(f"{ProjectName} data has been saved for the first time.")
      Log(f"{ProjectName} data has been saved for the first time. \nComparison Data = \n{ComparisonHtmlData}\n")
      #Delay each request
      time.sleep(1)
    #Check if data is the same
    else:
      if ComparisonFileData == ComparisonHtmlData:
        #Delay each request
        time.sleep(1)
        continue
      else:
        print(f'{ProjectName} website has been updated. {Url}')
        Log(f'{ProjectName} website has been updated. {Url}')

        #Else save the new comparispon data
        SaveFile(ProjectName, ComparisonHtmlData)
        SaveFile(ProjectName + ' Website', AllWebsiteData)

        #Save the Full website diff with project name, date and time.
        DiffAndSave(WebsiteFileData, AllWebsiteData, './FullWebsiteDiff/'+ ProjectName)

        #Save the comparison paragragh data diff with project name, date and time. Save the paragraph diif for those that don't user Inner Paragraph search.
        if InnerParagraphSearch == True:
          FullFilePathAndName = DiffAndSave(ComparisonFileData, ComparisonHtmlData, './Diff/' + ProjectName)
        else:
          ComparisonParagraphFileData = OpenDataFile(ProjectName + ' Paragraph')
          ComparisonParagraphHtmlData = PullParargraphHtmlData(HtmlData)
          FullFilePathAndName = DiffAndSave(ComparisonParagraphFileData, ComparisonParagraphHtmlData, './Diff/' + ProjectName)
          SaveFile(ProjectName + ' Paragraph', ComparisonParagraphHtmlData)

        #Save the comparison data diff filenames to the list
        if ProjectName not in DiffFilenamesDict.keys():
          DiffFilenamesDict[ProjectName] = []

        DiffFilenamesDict[ProjectName].append(FullFilePathAndName)

        #if more than 2 comparison data diff files, move to oldest to old file, update list
        if len(DiffFilenamesDict[ProjectName]) > 2:
          os.replace(DiffFilenamesDict[ProjectName][0], DiffFilenamesDict[ProjectName][0].replace("./Diff", "./OldDiff", 1))
          DiffFilenamesDict[ProjectName].pop(0) 

        #Save Dictionary to file
        SaveDictFile("DiffFilenamesDict", DiffFilenamesDict)

        #Delay each request
        time.sleep(1)

Main()
