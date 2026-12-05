# Website-Monitoring-Of-Advocacy-Projects
Monitors advocacy project websites for changes.

Visits websites in the UrlDict looking for changes. Depending on the where the project is hosted, looks for an updated publish date or just checks for changes in the website's content. If a website has been changed, stores the diff changes on `<p>` and `<a>` tags as these appears to be the only items that are important to monitor. Diff folder stores the 2 most recent diff changes. FullWebsiteDiff and OldDiff are kept for historical lookup.

Ottawa.ca has implemented bot protection so that is why a firefox private browser is opened when hitting the first ottawa.ca address. Using the developer tools I copy all the cookies values and past them into the program, it is able to complete the scan with those cookies.
