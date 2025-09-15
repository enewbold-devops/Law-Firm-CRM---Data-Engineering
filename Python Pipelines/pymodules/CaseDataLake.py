import os
import io
from azure.identity import DefaultAzureCredential
from azure.storage.blob import BlobServiceClient
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[2] / ".env", override=True)

import pandas as pd


# Acquire a credential object
# https://learn.microsoft.com/en-us/azure/developer/python/sdk/authentication-local-development-service-principal?tabs=azure-cli
# https://learn.microsoft.com/en-us/azure/storage/blobs/data-lake-storage-directory-file-acl-python?tabs=azure-ad

token_credential = DefaultAzureCredential(exclude_interactive_browser_credential=False) 
    

class CaseDatalake:
    def __init__(self, state: str, county: str, year: int):
        self._blobacct = "enewboldpowerbi"
        self._blobcont = "clerk-data"
        self._accesskey = os.getenv("AZURE_BLOB_ACCESSKEY")
        self._connect_string = f"DefaultEndpointsProtocol=https;AccountName={self._blobacct};AccountKey={self._accesskey};EndpointSuffix=core.windows.net"
        self._state = state
        self._county = county
        self._yr = year

    def uploadCSVBlob(self, fileblob, fileblobname: str, isPath: bool):
        account_url = f"https://{self._blobacct}.blob.core.windows.net"

        blob_service_client = BlobServiceClient(account_url, credential=self._accesskey)

        if isPath:
            subfolder = f"files/{self._state}/{self._county}/{self._yr}"

            blob_name = os.path.join(subfolder, os.path.basename(fileblob))

            blob_client = blob_service_client.get_blob_client(container=self._blobcont, blob=blob_name)

            with open(file=fileblob, mode="rb") as data:
                blob_client.upload_blob(data, blob_type="BlockBlob", overwrite=True)
        else:  
            container_client = blob_service_client.get_container_client(self._blobcont)

            blob_client = container_client.get_blob_client(f"files/{self._state}/{self._county}/{self._yr}/{fileblobname}")

            blob_client.upload_blob(fileblob.getvalue(), blob_type="BlockBlob", overwrite=True)

    
    def listCSVBlobDir(self) -> list:
        account_url = f"https://{self._blobacct}.blob.core.windows.net"
        blob_service_client = BlobServiceClient(account_url, credential=self._accesskey)

        container_client = blob_service_client.get_container_client(self._blobcont)

        subfolder = f"files/{self._state}/{self._county}/{self._yr}"

        blob_list = container_client.list_blobs(subfolder)
        csv_list = []
        for blob in blob_list:
            if ".csv" in blob.name:
                csv_list.append(blob.name)

        return csv_list
    
    def readCSVBlob(self, fileblobname):
        account_url = f"https://{self._blobacct}.blob.core.windows.net"
        blob_service_client = BlobServiceClient(account_url, credential=self._accesskey)

        blob_client = blob_service_client.get_blob_client(container=self._blobcont, blob=fileblobname)
        blob_data = blob_client.download_blob().content_as_text()

        return pd.read_csv(io.StringIO(blob_data))
        


class CaseDataLakehouse(CaseDatalake):
    def __init__(self):
        self.lakehouse = "url"
        self.fabricWksp = "powerbi://api.powerbi.com/v1.0/myorg/Case%20Data%20Model%20Workspace"