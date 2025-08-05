from azure.cosmos import CosmosClient
from azure.storage.blob import BlobServiceClient
import datetime, json

COSMOS_CONN_STR = "<your_cosmos_conn>"
BLOB_CONN_STR = "<your_blob_conn>"
DB_NAME = "billing"
COLL_NAME = "records"
BLOB_CONTAINER = "billing-archive"

# 1. Connect to Cosmos DB
client = CosmosClient.from_connection_string(COSMOS_CONN_STR)
container = client.get_database_client(DB_NAME).get_container_client(COLL_NAME)

# 2. Connect to Blob Storage
blob_client = BlobServiceClient.from_connection_string(BLOB_CONN_STR)
container_client = blob_client.get_container_client(BLOB_CONTAINER)

# 3. Query records older than 3 months
cutoff_date = (datetime.datetime.utcnow() - datetime.timedelta(days=90)).isoformat()
query = f"SELECT * FROM c WHERE c.timestamp < '{cutoff_date}'"

for item in container.query_items(query, enable_cross_partition_query=True):
    # Write to blob
    blob_name = f"{item['id']}.json"
    container_client.upload_blob(name=blob_name, data=json.dumps(item), overwrite=True)

    # Delete from Cosmos after successful archive
    container.delete_item(item=item, partition_key=item['partitionKey'])
