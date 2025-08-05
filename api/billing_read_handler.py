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
