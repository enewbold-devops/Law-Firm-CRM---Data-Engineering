import os
import pyspark
from pyspark.sql import SparkSession
from pyspark.sql import functions as F, types as T
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[2] / ".env", override=True)


class CaseDeltaLake:
    def __init__(self):
        self._blobacct = os.getenv("AZURE_DATALAKE_ACCOUNT_NAME")
        self._accesskey = os.getenv("AZURE_DATALAKE_ACCOUNT_KEY")
        self.bronze_db = os.getenv("LOCAL_DELTA_BRONZE_DB")
        self.silver_db = os.getenv("LOCAL_DELTA_SILVER_DB")
        #self._connect_string = f"AccountName={self._blobacct};AccountKey={self._accesskey};DefaultEndpointsProtocol=http;BlobEndpoint=http://127.0.0.1:10000/{self._blobacct};"

    def write_delta_bronze(self, df: pyspark.sql.DataFrame, df_name: str, sparkDAG: SparkSession) -> None:
        """
        Write a dataframe as a Delta table into the emulator container at subpath.
        Example subpath: 'delta/case_charges'
        """
        try:
            #account_url = f"https://{self._blobacct}.blob.core.windows.net"
            print(f"DataFrame name: {df_name}")

            delta_path = f"abfss://{self.bronze_db}@{self._blobacct}.dfs.core.windows.net/tables/{df_name}"

             # Write DataFrame to Delta (blocking)
           
            df.write.format("delta").mode("overwrite") \
                .option("overwriteSchema", "true") \
                .option("delta.autoOptimize.optimizeWrite", "true") \
                .option("delta.autoOptimize.autoCompact", "true") \
                .save(delta_path)

            # Refresh Spark catalog and create table
            '''sparkDAG.sql(f"DROP TABLE IF EXISTS bronze.{df_name}")
            sparkDAG.sql(f"CREATE TABLE bronze.{df_name} USING DELTA LOCATION '{delta_path}'")
            sparkDAG.catalog.clearCache()'''

            #bronze_df = sparkDAG.read.format("delta").load(delta_path)

            return None

        except Exception as e:
            print(f"Error writing Delta Bronze table: {e}")
            raise


        