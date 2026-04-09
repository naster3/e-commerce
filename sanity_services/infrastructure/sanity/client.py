"""Sanity API client implementation."""

from __future__ import annotations

from functools import lru_cache
from typing import Any, Dict, List, Optional
from urllib.parse import quote, urlencode

import requests

from sanity_services.config.settings import Config


class SanityClient:
    """Client for interacting with Sanity CMS."""

    def __init__(self):
        self._validate_config()
        self.project_id = Config.SANITY_PROJECT_ID
        self.dataset = Config.SANITY_DATASET
        self.token = Config.SANITY_TOKEN
        self.api_version = Config.SANITY_API_VERSION
        self.use_cdn = Config.SANITY_USE_CDN
        self.base_url = self._build_base_url()
        self.query_url = f"{self.base_url}/data/query/{self.dataset}"
        self.mutate_url = f"{self.base_url}/data/mutate/{self.dataset}"
        self.headers = {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json",
        }

    def _validate_config(self) -> None:
        if not Config.SANITY_PROJECT_ID:
            raise ValueError("SANITY_PROJECT_ID es requerido")
        if not Config.SANITY_TOKEN:
            raise ValueError("SANITY_TOKEN es requerido")
        if not Config.SANITY_DATASET:
            raise ValueError("SANITY_DATASET es requerido")

    def _build_base_url(self) -> str:
        subdomain = "apicdn" if self.use_cdn else "api"
        return f"https://{self.project_id}.{subdomain}.sanity.io/v{self.api_version}"

    def query(self, groq_query: str, params: Optional[Dict[str, Any]] = None) -> Any:
        try:
            query_params = {"query": groq_query}
            if params:
                query_params.update(params)
            url = f"{self.query_url}?{urlencode(query_params, quote_via=quote)}"
            response = requests.get(url, headers=self.headers, timeout=30)
            response.raise_for_status()
            data = response.json()
            return data.get("result", [])
        except requests.exceptions.Timeout as exc:
            raise Exception("Timeout al ejecutar query en Sanity") from exc
        except requests.exceptions.HTTPError as exc:
            raise Exception(
                f"Error HTTP al ejecutar query en Sanity: {exc.response.status_code}"
            ) from exc
        except requests.exceptions.RequestException as exc:
            raise Exception(f"Error al ejecutar query en Sanity: {exc}") from exc
        except ValueError as exc:
            raise Exception(f"Error al parsear respuesta JSON de Sanity: {exc}") from exc

    def get_document(self, doc_id: str) -> Optional[Dict[str, Any]]:
        if not doc_id:
            raise ValueError("doc_id es requerido")

        try:
            groq_query = f'*[_id == "{doc_id}"][0]'
            result = self.query(groq_query)
            if isinstance(result, dict):
                return result
            if isinstance(result, list):
                return result[0] if result else None
            return None
        except Exception as exc:
            raise Exception(f"Error al obtener documento {doc_id}: {exc}") from exc

    def get_documents(self, doc_type: str, filters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        if not doc_type:
            raise ValueError("doc_type es requerido")

        try:
            groq_query = f'*[_type == "{doc_type}"]'
            if filters:
                filter_conditions = self._build_filter_conditions(filters)
                if filter_conditions:
                    groq_query = f'*[_type == "{doc_type}" && {filter_conditions}]'
                if "order" in filters:
                    groq_query += f' | order({filters["order"]})'
                if "limit" in filters:
                    groq_query += f'[0...{filters["limit"]}]'
            return self.query(groq_query)
        except Exception as exc:
            raise Exception(f"Error al obtener documentos de tipo {doc_type}: {exc}") from exc

    def _build_filter_conditions(self, filters: Dict[str, Any]) -> str:
        conditions: List[str] = []
        for key, value in filters.items():
            if key in {"order", "limit"}:
                continue
            if isinstance(value, bool):
                conditions.append(f"{key} == {str(value).lower()}")
            elif isinstance(value, str):
                conditions.append(f'{key} == "{value}"')
            elif isinstance(value, (int, float)):
                conditions.append(f"{key} == {value}")
        return " && ".join(conditions)


@lru_cache(maxsize=1)
def get_sanity_service() -> SanityClient:
    return SanityClient()


class LazySanityServiceProxy:
    def __getattr__(self, item: str) -> Any:
        return getattr(get_sanity_service(), item)


sanity_service = LazySanityServiceProxy()

__all__ = ["SanityClient", "get_sanity_service", "sanity_service"]
