# azure-cost-optimization-billing
Cost Optimization Solution for Serverless Architecture using Azure Cosmos DB and Blob Storage
Great, Poorna. Here's a complete solution proposal addressing the cost optimization challenge with your existing Azure Cosmos DB setup, tailored to meet all your constraints and bonus requirements:

---

## ✅ **Solution Overview**

We'll implement **tiered storage** using Azure services by **archiving records older than 3 months** from Cosmos DB to **Azure Blob Storage** (hot/cool tier). The main Cosmos DB will only retain recent records.

When a user requests an old record, your existing APIs will **transparently retrieve from Blob Storage** if not found in Cosmos DB, **without changing the API contract.**

---

### 🧱 **Architecture Diagram**

I'll describe it here, but I can generate a visual as well if you want:

```
                     ┌────────────────────┐
                     │    Client/API      │
                     └────────┬───────────┘
                              │
                ┌────────────▼────────────┐
                │   Azure Function App    │  (Read/Write Handler)
                └────┬────────────┬───────┘
                     │            │
         ┌───────────▼──┐     ┌───▼────────────┐
         │ Cosmos DB    │     │ Azure Blob     │
         │ (Recent Data)│     │ (Archived Data)│
         └──────────────┘     └────────────────┘
                 ▲
                 │
        ┌────────┴────────────┐
        │ Azure Data Factory  │ (or Durable Func Timer)
        └─────────────────────┘
```

---

## 🧩 **Key Components**

### 1. **Cosmos DB**

* Stores active records (last 3 months).
* TTL enabled to expire old records *after confirmation of archival*.

### 2. **Azure Blob Storage (Hot/Cool Tier)**

* Stores archived records (in JSON or Avro format).
* Uses cost-effective storage.

### 3. **Azure Data Factory (or Durable Function)**

* Scheduled job that:

  * Queries old records (> 3 months).
  * Moves them to Blob Storage.
  * Deletes from Cosmos DB post-confirmation.

### 4. **Function App Enhancements**

* On a **read request**, first look up Cosmos DB.
* If not found, fallback to Blob Storage, deserialize, and return.

---

## 💻 **Implementation Plan**

### ⚙️ Archival Script (Python Pseudocode)

```python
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
```

---

### ⚙️ API Update (Read Fallback – Transparent Logic)

Add this logic to your API backend function:

```python
def get_billing_record(record_id):
    try:
        return cosmos_db.get(record_id)
    except NotFoundError:
        # fallback to blob storage
        blob = blob_client.get_blob_client(container='billing-archive', blob=f'{record_id}.json')
        if blob.exists():
            data = blob.download_blob().readall()
            return json.loads(data)
        else:
            raise RecordNotFoundError()
```

---

## ✅ **Meeting the Constraints**

| Constraint                   | Solution                                                         |
| ---------------------------- | ---------------------------------------------------------------- |
| No API Change                | Read logic includes fallback transparently                       |
| No Downtime                  | Archival is batch/background, no interruptions                   |
| No Data Loss                 | Record only deleted post-confirmation of upload                  |
| Simplicity & Maintainability | Uses native Azure services with minimal custom code              |
| Access Latency Tolerance     | Azure Blob (hot/cool tier) offers sub-second to few seconds read |

---

## 💵 **Cost Optimization Summary**

| Tier              | Service             | Notes                            |
| ----------------- | ------------------- | -------------------------------- |
| Hot data (active) | Cosmos DB           | Limited to 3 months              |
| Cold data         | Blob Storage (Cool) | Cheaper, tiered based on age     |
| Query savings     | Cosmos RU reduced   | Because read volume is now lower |
| Storage savings   | TBs of JSON in Blob | Fraction of Cosmos DB price      |

---

## 📁 GitHub Repository Structure

```
azure-cost-optimization/
├── archive_logic/
│   └── archive_old_billing_records.py
├── api/
│   └── billing_read_handler.py
├── infra/
│   └── terraform/ (optional Infra-as-code)
└── README.md
```

> Let me know if you'd like me to prepare this repo for you and generate an architecture image!

---

Would you like:

* 📂 The GitHub repo created and zipped?
* 🖼️ A diagram image rendered?
* 📜 A step-by-step deployment guide (for Data Factory, Function App, etc.)?

Let me know, and I’ll provide all the artifacts.
