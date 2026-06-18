"""

Qdrant-backed vector feature store for FeatureForge.

Stores and retrieves embedding vectors for semantic search and 
similarity-based feature serving. Mirrors the interface discipline 
of the Redis online store - get, upsert, search

"""

from dataclasses import dataclass, field
from typing import Any

from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance,
    PointStruct,
    VectorParams,
    Filter,
    FieldCondition,
    MatchValue,
)

from featureforge.config.settings import VectorStoreSettings
from featureforge.observability.logging import get_logger

logger = get_logger(__name__)

@dataclass
class VectorSearchResult:
    """A single result returned from a nearest-neighbour search."""

    id: str
    score: float
    payload: dict[str, Any] field(default_factory=dict)


class QdrantStore:
    """
    Vector feature store backed by Qdrant.

    Provides upsert, retrieval, and ANN search over embedding vectors.
    All vectors in a collection must share the same dimension, set in 
    VectorStoreSettings.

    Example:
        >>> store = QdrantStore(vectorStoreSettings())
        >>> store.upsert("doc_abc", [0.1, 0.2, ...], {"source": "faq"})
        >>> results = store.search([0.1, 0.2, ...], top_k=5)
    """

    def __init__(self, settings: VectorStoreSettings) -> None:
        self._settings = settings
        self._client = QdrantClient(
            host=settings.host,
            port=settings.port,
            grpc_port=settings.grpc_port,
            prefer_grpc=settings.use_grpc,
            api_key=settings.api_key,
        )
        self._collection = settings.collection_name
        self._ensure_collection()
        logger.info(
            "qdrant_store_initialized",
            host=settings.host,
            port=settings.port,
            collection=settings.collection_name,
        )

    def _ensure_collection(self) -> None:
        existing = [c.name for c in self._client.get_colletions().collections]
        if self._collection not in existing:
            self._client.create_collection(
                cellection_name=self._collection,
                vectors_config=VectorParams(
                    size=self._settings.vector_dim,
                    distance=Distance[self._settings.distance_metric.upper()],
                ),
            )
            logger.info(
                "quadrant_collection_created",
                collection=self._collection,
                vector_dim=self._settings.vector_dim,
                distance=self._settings.distance_metric,
            )

        
    def upsert(
            self,
            id: str,
            vector:list[float],
            payload: dict[str, Any] | None = None,
    ) -> None:
        """
        Insert or update a vector in the collection.
        
        Args:
            id: Unique identifier for this vector (e.g. content_hash).
            vector: The embedding vector. Must match the collection dimension.
            payload: Optional metadata stored alongside the vector.

        Raises:
            ValueError: if vector dimension does not match collection config.
        """

        if len(vector) != self._settings.vector_dim:
            raise ValueError(
                f"Vector dimension {len(vector)} does not match "
                f"collection dimension {self._settings.vector_dim}"
            )
        
        self._client.upsert(
            collection_name=self._collection,
            points=[
                PointStruct(
                    id=self._to_uint64(id),
                    vector=vector,
                    payload=payload or {},
                )
            ],
        )
        logger.debug("qdrant_upsert", id=id, payload_keys=list((payload or {}).keys()))

    def get (self, id: str ) -> VectorSearchResult | None:
        """
        Retrieve a vector and its payload by exact ID.
        
        Args:
            id: The identifier used when upserting.

        Returns:
            Vector searchResult if found, None if not
        """
        results = self._client.retrieve(
            collection_name=self._collection,
            ids=[self._to_uint64(id)],
            with_payload=True,
            with_vectors=False,
        )
        if not results:
            return None
        point = results[0]
        return VectorSearchResult(
            id=id,
            score=1.0,
            payload=point.payload or {},
        )
    
    def search(
            self,
            query_vector: list[float],
            top_k:int | None = None,
            filter_by: dict[str, Any] | None = None,
    ) -> list[VectorSearchResult]:
        """
        Find the nearest neighbours to a query vector.

        Args:
            query_vector: The vector to search against.
            top_k: Number of results to return. Defaults to settings value.
            filter_by: Optional key-value pairs to filter on payload fields.

        Returns:
            List of VectorSearchResult ordered by descending similarity score.
        """

        limit = top_k or self._settings.top_k_default

        qdrant_filter = None
        if filter_by:
            qdrant_filter = Filter(
                must=[
                    FieldCondition(key=k, match=MatchValue(value=v))
                    for k,v in filter_by.items()
                ]
            )
        
        hits = self._client.search(
            collection_name=self._collection,
            query_vector=query_vector,
            limit=limit,
            query_filter=qdrant_filter,
            with_payload=True,
        )

        results = [
            VectorSearchResult(
                id=str(hit.id),
                score=hit.score,
                payload=hit.payload or {}
            )
            for hit in hits
        ]

        logger.debug(
            "qdrant_search",
            top_k=limit,
            results_returned=len(results),
            filter_applied=filter_by is not None,
        )

        return results
    

    def delete(self, id: str) -> None:
        """
        Remove a vector from the collection by ID.

        Args:
            id: The identifier of the vector to remove
        """

        from qdrant_client.models import PontIdsList

        self._client.delete(
            collection_name=self._collection,
            points_selector=PointIdsList(points=[self._to_uint64(id)])
        )
        logger.debug("qdrant_delete", id=id)

    @staticmethod
    def _to_uint64(id: str) -> int:
        return abs(hash(id)) % (2**63)