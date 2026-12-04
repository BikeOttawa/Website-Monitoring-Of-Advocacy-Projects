#Converts a burp request string into a python dictionary.

def CreateWebRequestDict(WebRequestString):
	WebRequestDictionary = {}
	WebRequestLineList = WebRequestString.split('\n')

  #Separate out the data and the headers.
	for Line in range(len(WebRequestLineList)):
		##print(repr(WebRequestLineList[Line]))
		if WebRequestLineList[Line] == '':
			HeadersList = WebRequestLineList[1:Line]
			DataList = WebRequestLineList[Line:]
			break

	HeadersDictionary = {}
	for Item in HeadersList:
		TemporaryList = Item.split(':', 1)
		HeadersDictionary[TemporaryList[0]] = TemporaryList[1][1:]

	WebRequestDictionary['Headers'] = HeadersDictionary

	WebRequestInfoList = WebRequestLineList[0].split(' ')
	WebRequestDictionary['Request'] = WebRequestInfoList[0]

	URL = 'https://' + WebRequestDictionary['Headers']['Host'] + WebRequestInfoList[1]
	WebRequestDictionary['URL'] = URL

	#GET DATA SENT IN A POST
	Error = 0
	while Error == 0:
		try:
			DataList.remove('')
		except:
			Error = 1

	if DataList == []:
		pass
	else:
		WebRequestDictionary['Data'] = DataList[0]

	return WebRequestDictionary