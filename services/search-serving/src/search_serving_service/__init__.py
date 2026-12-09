"""Search Projection & OpenSearch CDC Serving Service."""
from packages.infrastructure.opensearch_cdc_sync import OpenSearchCDCSyncClient, get_opensearch_client
__all__ = ["OpenSearchCDCSyncClient", "get_opensearch_client"]
