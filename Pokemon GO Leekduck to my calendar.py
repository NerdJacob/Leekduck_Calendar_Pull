from __future__ import print_function
import datetime
import os.path
import os 
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
# pip install google-auth-oauthlib
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
# pip install --upgrade google-api-python-client
try:
    import requests
except:
    import sys
    import subprocess
    subprocess.check_call([sys.executable, '-m', 'pip', 'install', 'requests'])
    import requests
try:
    from bs4 import BeautifulSoup
except:
    import sys
    import subprocess
    subprocess.check_call([sys.executable, '-m', 'pip', 'install', 'beautifulsoup4'])
    from bs4 import BeautifulSoup
# ↑ Modules and setup
import time
import datetime
import re

os.chdir('/Users\jacob\OneDrive\Documents\Python')

print('Starting...')
dst_check = "2024-11-02T00:00:00.000"
print(f'Our Daylight Savings Check is {dst_check}')


#    Web pull ↓
url = 'https://leekduck.com/events/index/'
response = requests.get(url)
html = response.content
# ↑ html is the full code for the site 

events = []
leek_pull = html.decode('utf-8')
event_full_details_array = re.findall('event-header-item-wrapper((.|\n)*?)<\/a', leek_pull)

# If modifying these scopes, delete the file token.json.
SCOPES = ['https://www.googleapis.com/auth/calendar']

list_of_calendar_entires = []

def main():
    """Shows basic usage of the Google Calendar API.
    Prints the start and name of the next 10 events on the user's calendar.
    """
    creds = None

    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                'credentials.json', SCOPES)
            creds = flow.run_local_server(port=0)
        # Save the credentials for the next run
        with open('token.json', 'w') as token:
            token.write(creds.to_json())

    try:
        service = build('calendar', 'v3', credentials=creds)

        # Call the Calendar API
        now = datetime.datetime.utcnow().isoformat() + 'Z'  # 'Z' indicates UTC time
        print('Getting the upcoming events')
        events_result = service.events().list(calendarId='primary', timeMin=now,
                                              maxResults=200, singleEvents=True,
                                              orderBy='startTime').execute()
        events = events_result.get('items', [])

        if not events:
            print('No upcoming events found.')
            return

        # Prints the start and name of the next 10 events
        for event in events:
            start = event['start'].get('dateTime', event['start'].get('date'))
            print(start, event['summary'])
            list_of_calendar_entires.append(event['summary'])
        
        print('Current calendar pull complete.')

        for n in range(len(event_full_details_array)):
            # print(f'Entry {n} of {len(event_full_details_array)}')
            this_run = event_full_details_array[n]
            titles = ""
            match_title = ""
            start_times = ""
            end_times = ""
            locations = ""

            try:
                titles = re.findall('<h2>(.+)<\/h2>',this_run[0])
                start_times = re.findall('data-event-start-date-check="(\d{4}-\d{2}-\d{2}T\d\d:\d\d)',this_run[0])
                event_start_time = start_times[0]+":00.000"        
                end_times = re.findall('data-event-end-date="(\d{4}-\d{2}-\d{2}T\d\d:\d\d)', this_run[0])    
                event_end_time = end_times[0]+":00.000"
                print(f"{titles[0]}`n{event_start_time}`n{event_end_time}")
                if event_start_time < dst_check:
                    start_time_zone = "GMT-04:00"
                else:
                    start_time_zone = "GMT-05:00"
                if event_end_time < dst_check:
                    end_time_zone = "GMT-04:00"
                else:
                    end_time_zone = "GMT-05:00"
                try:
                    if titles[0] in list_of_calendar_entires:
                        print('\nGotta catch \'em all\n')
                    else:
                        print(f'Adding {titles[0]}')
                        event = {
                            "summary": titles[0],
                            "location": "Pokémon GO",
                            "description": "Pokémon GO Event",
                            "colorId": 6,
                            "start": {
                                "dateTime": event_start_time,
                                "timeZone": start_time_zone
                                    },
                            "end": {
                                "dateTime": event_end_time,
                                "timeZone": end_time_zone
                            },
                            "attendees": [
                                {"email": "Chelsea.markarian@gmail.com"}
                            ]
                        }
                        event = service.events().insert(calendarId="primary", body=event).execute()
                        print(f"Event created?")    
                except:
                    pass            
            except:
                pass

    except HttpError as error:
        print('An error occurred:', error)

if __name__ == '__main__':
    main()

now = datetime.datetime.now()

    
print(f'Done at {now.strftime("%Y-%m-%d %H:%M:%S")}.') 
