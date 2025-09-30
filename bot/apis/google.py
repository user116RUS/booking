import logging
import pytz
from datetime import datetime, timedelta
from traceback import format_exc
from typing import List

import httplib2
from django.conf import settings
from googleapiclient.errors import HttpError
from googleapiclient import discovery
from google.oauth2 import service_account
from oauth2client.service_account import ServiceAccountCredentials


class GoogleSheetsAPI:
    def __init__(self, spreadsheet_id: str):
        self._CREDENTIALS_FILE = settings.BASE_DIR / "bot" / "static" / "google_cred.json"

        self.analytics_spreadsheet_id = spreadsheet_id

        credentials = ServiceAccountCredentials.from_json_keyfile_name(
            self._CREDENTIALS_FILE,
            ["https://www.googleapis.com/auth/spreadsheets", "https://www.googleapis.com/auth/drive"],
        )
        http_auth = credentials.authorize(httplib2.Http())

        self._service = discovery.build("sheets", "v4", http=http_auth)

    @property
    def sheet(self) -> str:
        current_month = str(datetime.now().month)
        sheets_name = self.get_or_create_sheet(current_month)
        return sheets_name

    def append_row(self, data: List[str]) -> None:
        """
        Appends row to receipts google sheets file
        Args:
            data: List[str] - row to append
        """
        try:
            self._service.spreadsheets().values().append(
                spreadsheetId=self.analytics_spreadsheet_id,
                range=f"{self.sheet}!A:G",
                valueInputOption="USER_ENTERED",
                body={"majorDimension": "ROWS", "values": [data]},
            ).execute()
        except Exception as e:
            logging.error(f"Cannot append row to Google sheets. {e} {format_exc()}")

    def get_or_create_sheet(self, sheet_name: str):
        """Получает лист по имени, если его нет - создает."""
        try:
            result = self._service.spreadsheets().get(
                spreadsheetId=self.analytics_spreadsheet_id
            ).execute()
            sheet_titles = [sheet["properties"]["title"] for sheet in result["sheets"]]

            if sheet_name in sheet_titles:
                return sheet_name

            body = {
                "requests": [
                    {
                        "addSheet": {
                            "properties": {
                                "title": sheet_name
                            }
                        }
                    }
                ]
            }
            self._service.spreadsheets().batchUpdate(
                spreadsheetId=self.analytics_spreadsheet_id,
                body=body
            ).execute()
            return sheet_name
        except Exception as e:
            logging.error(f"Cannot get or create sheet: {e} {format_exc()}")
            raise

    def get_sheet_id_by_name(self, sheet_name:str) -> int:
        try:
            response = self._service.spreadsheets().get(
                spreadsheetId=self.analytics_spreadsheet_id,
                includeGridData=False  # Don't fetch data, just metadata
            ).execute()

            sheets = response.get('sheets', [])
            for sheet in sheets:
                if sheet.get('properties', {}).get('title') == sheet_name:
                    return sheet['properties']['sheetId']

            logging.warning(f"Sheet with name '{sheet_name}' not found in spreadsheet.")
            return -1

        except HttpError as error:
            logging.error(f"Error getting sheet ID: {error}")
            return -1

    def cancel_booking(self, booking_pk: int) -> bool:
        """
        Cancels a booking by setting the total sum to 0 and coloring the row red.

        Args:
            booking_pk: The primary key of the booking to cancel.

        Returns:
            True if the booking was successfully canceled, False otherwise.
        """
        try:
            # Find the row containing the booking PK
            response = self._service.spreadsheets().values().get(
                spreadsheetId=self.analytics_spreadsheet_id,
                range=f"{self.sheet}!G:G",
            ).execute()

            values = response.get('values', [])
            if values:
                for row_index, row in enumerate(values):
                    if row and row[0] == str(booking_pk):
                        # Correct Row Indexing
                        row_index_for_update = row_index + 1  # Adjust for 0-based indexing in values list

                        # Set the total sum to 0
                        update_data = [{"range": f"{self.sheet}!F{row_index_for_update}", "values": [[0]]}]
                        self._service.spreadsheets().values().batchUpdate(
                            spreadsheetId=self.analytics_spreadsheet_id,
                            body={"valueInputOption": "USER_ENTERED", "data": update_data},
                        ).execute()

                        # Color the row red
                        request_body = {
                            "requests": [
                                {
                                    "repeatCell": {
                                        "range": {
                                            "sheetId": self.get_sheet_id_by_name(self.sheet),
                                            "startRowIndex": row_index_for_update - 1,  # Use correct index
                                            "endRowIndex": row_index_for_update,
                                            "startColumnIndex": 0,
                                            "endColumnIndex": 7
                                        },
                                        "cell": {
                                            "userEnteredFormat": {
                                                "backgroundColor": {
                                                    "red": 1.0,
                                                    "green": 0.0,
                                                    "blue": 0.0
                                                }
                                            }
                                        },
                                        "fields": "userEnteredFormat.backgroundColor"
                                    }
                                }
                            ]
                        }
                        self._service.spreadsheets().batchUpdate(
                            spreadsheetId=self.analytics_spreadsheet_id,
                            body=request_body
                        ).execute()

                        return True  # Booking canceled successfully

            logging.warning(f"Booking with PK {booking_pk} not found in Google Sheets.")
            return False

        except HttpError as error:
            logging.error(f"Error canceling booking: {error}")
            return False

    def get_all_rows_by_page_name(self, page_name: str) -> List[List[str]]:
        """
        Retrieves all rows from a specific page (sheet) in the Google Sheet as a list of lists.

        Args:
            page_name: The name of the sheet to retrieve data from.

        Returns:
            A list of lists, where each inner list represents a row in the sheet.
            Each element in the inner list represents a cell value in the row.
            Returns an empty list if the sheet is not found or there's an error.
        """
        try:
            sheet_id = self.get_sheet_id_by_name(page_name)
            if sheet_id == -1:
                return []  # Sheet not found

            # Get all data from the specified sheet
            response = self._service.spreadsheets().values().get(
                spreadsheetId=self.analytics_spreadsheet_id,
                range=f"{page_name}!A:Z"  # Assuming data in columns A to Z
            ).execute()

            values = response.get('values', [])
            return values  # Return the list of rows

        except HttpError as error:
            logging.error(f"Error getting rows from sheet '{page_name}': {error}")
            return []


"""
Информация о написании данного класса взята с сайта:
https://habr.com/ru/articles/525680/
"""


class GoogleCalendarAPI:
    def __init__(self):
        self._scope = ['https://www.googleapis.com/auth/calendar']
        self.SERVICE_ACCOUNT_FILE = settings.BASE_DIR / "bot" / "static" / "calendar-input.json"
        self.credentials = service_account.Credentials.from_service_account_file(self.SERVICE_ACCOUNT_FILE, scopes=self._scope)
        self.service = discovery.build('calendar', 'v3', credentials=self.credentials)

    def create_event(self, calendar_id, summary, start_datetime, end_datetime):

        event = {
            'summary': summary,
            'start': {
                'dateTime': start_datetime.isoformat(),
                'timeZone': 'Europe/Moscow',
            },
            'end': {
                'dateTime': end_datetime.isoformat(),
                'timeZone': 'Europe/Moscow',
            },
        }

        event = self.service.events().insert(calendarId=calendar_id, body=event).execute()

    def get_events_list(self, calendar_id):
        now = datetime.utcnow().isoformat() + 'Z'
        events_result = self.service.events().list(calendarId=calendar_id,
                                                   timeMin=now,
                                                   maxResults=10, singleEvents=True,
                                                   orderBy='startTime').execute()
        events = events_result.get('items', [])

        if not events:
            return 'No upcoming events found.'
        for event in events:
            start = event['start'].get('dateTime', event['start'].get('date'))
            return start, event['summary']

    def get_day_events(self, calendar_id, date=None):
        """
        Получает список событий на указанную дату.
        Если дата не указана, используется текущая дата.
        """
        time_min = datetime.strptime(date, '%Y-%m-%d').isoformat() + 'Z'
        time_max = (datetime.strptime(date, '%Y-%m-%d') + timedelta(days=1)).isoformat() + 'Z'

        events_result = self.service.events().list(
            calendarId=calendar_id,
            timeMin=time_min,
            timeMax=time_max,
            singleEvents=True,
            orderBy='startTime'
        ).execute()
        return events_result.get('items', [])

    def delete_event_by_start_time(self, calendar_id, start_datetime):
        moscow_tz = pytz.timezone('Europe/Moscow')
        start_datetime = start_datetime.astimezone(moscow_tz)
        start_datetime_str = start_datetime.isoformat()

        events_result = self.service.events().list(
            calendarId=calendar_id,
            timeMin=start_datetime_str,
            maxResults=1,
            singleEvents=True,
            orderBy='startTime'
        ).execute()
        events = events_result.get('items', [])

        if events:
            event = events[0]
            event_id = event['id']
            self.service.events().delete(calendarId=calendar_id, eventId=event_id).execute()
            return f"Событие '{event['summary']}' удалено из календаря."
        else:
            return "Событие не найдено."
