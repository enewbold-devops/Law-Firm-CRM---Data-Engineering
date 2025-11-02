import os
import calendar
from datetime import datetime
import pandas as pd
import requests as api
from io import StringIO
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[2] / ".env", override=True)

broward_auth_key = os.getenv("BROWARD_CLERK_APIKEY")
broward_clerk_url = os.getenv("BROWARD_CLERK_URL")

import pymodules.CaseDataLake as cl

def apiClosedCases(courttype: str, startDate: str, endDate: str, cnt: int) -> pd.DataFrame:
    '''
    Method to get all closed cases by disposition.
    @startDate & @endDate: 
    #Provide a date range with maximum of 31 days in the current month when a hearing was held on the case.
    '''

    url = f"{broward_clerk_url}/search_disposition.json"
    params = {
        "auth_key": broward_auth_key,
        "date": f"{startDate},{endDate}",
        "court_type_code": f"{courttype}",
        "page_number": cnt,
        "disposition_code": "All",
        "case_disposition_code": "closed"
    }
    response = api.get(url, params)
    case_df = pd.DataFrame(response.json())

    return case_df

def apiOpenCases(courttype, casetype, startDate, endDate) -> pd.DataFrame:

    url = f"{broward_clerk_url}/search_cases_filed.json"
    params = {
        "auth_key": broward_auth_key,
        "date_to_use": "filed",
        "date": f"{startDate},{endDate}",
        "court_type_code": f"{courttype}",
        "case_type_code": f"{casetype}",
        "case_disposition_code": "open"
    }
    response = api.get(url, params)
    case_df = pd.DataFrame(response.json())

    return case_df

def apiCasesByAtty(partyname, courttype, disposition) -> dict:
    url= f"{broward_clerk_url}/search_party_name.json"

    params={
        "auth_key": broward_auth_key,
        "person_name": f"{partyname}",
        "court_type_code": f"{courttype}",
        "party_type_code": "AT",
        "case_disposition_code": disposition
    }

    response = api.get(url, params)
    caseData = response.json()

    return caseData


def apiChargeData(caseNo) -> list:

    url= f"{broward_clerk_url}/case/{caseNo}/charges.json"
    params={
        "auth_key": broward_auth_key
    }

    response = api.get(url, params)
    chargeData = response.json()

    return chargeData["ChargeList"]

def apiDispositionData(caseNo) -> dict:

    url= f"{broward_clerk_url}/case/{caseNo}/crim_dispositions.json"
    params={
        "auth_key": broward_auth_key
    }

    response = api.get(url, params)
    dispositionData = response.json()

    return dispositionData


def apiEventData(caseNo) -> list | None:
    broward_auth_key = os.getenv("BROWARD_CLERK_APIKEY")
    broward_clerk_url = os.getenv("BROWARD_CLERK_URL")

    url = f"{broward_clerk_url}/case/{caseNo}/events_and_documents.json"
    params = {"auth_key": broward_auth_key}

    response = api.get(url, params)
    eventData = response.json()

    if eventData is None or "EventList" not in eventData.keys():
        return None
    else:
        return eventData["EventList"]
    
def apiPartyData(caseNo) -> list | None:
    broward_auth_key = os.getenv("BROWARD_CLERK_APIKEY")
    broward_clerk_url = os.getenv("BROWARD_CLERK_URL")

    url = f"{broward_clerk_url}/case/{caseNo}/parties.json"
    params = {"auth_key": broward_auth_key}

    response = api.get(url, params)
    partyData = response.json()

    if partyData is None or "PartyList" not in partyData.keys():
        return None
    else:
        return partyData["PartyList"]



def LoadCases(yr: int, court: str):
    """
    Method to load the date from Broward Clerk to train the machine learning for associated Charges.
    Also to associate training for Charges on cases' Events & Documents filed
    @court = "FEL","TM","FAM","CV" => Felony, Traffic/Misdemeanor, Family, or Civil
    @yr = "2023" four number year
    """
    month = 1
    year_cases_df = pd.DataFrame()

    while month < 13:
        max_day = calendar.monthrange(yr, month)[1]
        ignoreIndex = False

        if month > 1:
            ignoreIndex = True

        if month < 10:
            mm = f"0{str(month)}"
            cases = apiClosedCases(court, "ALL", f"{yr}-{mm}-01", f"{yr}-{mm}-{max_day}")  
            year_cases_df = pd.concat([year_cases_df, cases], ignore_index = True)
        else:
            cases = apiClosedCases(court, "ALL", f"{yr}-{month}-01", f"{yr}-{month}-{max_day}")
            year_cases_df = pd.concat([year_cases_df, cases], ignore_index = True)

        month += 1

    csvFileBuffer = StringIO()
    csvFileName = f"{court}-Cases-{yr}.csv"

    year_cases_df.to_csv(csvFileBuffer, index=False)

    x = cl.CaseDatalake("FL", "Broward", yr)

    x.uploadCSVBlob(csvFileBuffer, csvFileName, isPath=False)

    #f"{court}-Cases-{yr}.csv"

def LoadTestCase(yr: int, court: str):
    """
    Method to load the date from Broward Clerk to train the machine learning for associated Charges.
    Also to associate training for Charges on cases' Events & Documents filed
    @court = "FEL","TM","FAM","CV" => Felony, Traffic/Misdemeanor, Family, or Civil
    @yr = "2023" four number year
    """
    year_cases_df = pd.DataFrame()

    
    cases = apiClosedCases(court, "ALL", "2020-01-01", "2020-01-22")  
    year_cases_df = pd.concat([year_cases_df, cases], ignore_index = True)


    csvFileBuffer = StringIO()
    csvFileName = f"{court}-Test-Cases-{yr}.csv"

    year_cases_df.to_csv(csvFileBuffer, index=False)

    x = cl.CaseDatalake("FL", "Broward", yr)

    x.uploadCSVBlob(csvFileBuffer, csvFileName, isPath=False)