import json
import urllib.request
import urllib.parse
from typing import Dict, Any, List, Optional
from app.core.config import settings


class SolrClient:
    """
    High-performance Apache Solr 9.x HTTP Client Wrapper with eDisMax Query support.
    """

    def __init__(self, base_url: Optional[str] = None):
        self.base_url = (base_url or settings.sync_solr_url).rstrip("/")
        self.select_url = f"{self.base_url}/select"
        self.update_url = f"{self.base_url}/update"
        self.admin_ping_url = f"{self.base_url}/admin/ping"

    def ping(self) -> bool:
        try:
            url = f"{self.admin_ping_url}?wt=json"
            req = urllib.request.Request(url, headers={"User-Agent": "JobAggregatorSolrClient/1.0"})
            with urllib.request.urlopen(req, timeout=5) as resp:
                if resp.status == 200:
                    data = json.loads(resp.read().decode("utf-8"))
                    return data.get("status") == "OK"
        except Exception:
            return False
        return False

    def add_documents(self, docs: List[Dict[str, Any]], commit: bool = True) -> Dict[str, Any]:
        """
        Batch adds documents to Solr Inverted Index.
        """
        url = f"{self.update_url}?commit={'true' if commit else 'false'}"
        payload = json.dumps(docs).encode("utf-8")
        req = urllib.request.Request(
            url,
            data=payload,
            headers={"Content-Type": "application/json", "User-Agent": "JobAggregatorSolrClient/1.0"},
            method="POST"
        )
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode("utf-8"))

    def delete_all(self, commit: bool = True) -> Dict[str, Any]:
        """
        Deletes all documents in the Solr Core.
        """
        url = f"{self.update_url}?commit={'true' if commit else 'false'}"
        payload = json.dumps({"delete": {"query": "*:*"}}).encode("utf-8")
        req = urllib.request.Request(
            url,
            data=payload,
            headers={"Content-Type": "application/json", "User-Agent": "JobAggregatorSolrClient/1.0"},
            method="POST"
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            return json.loads(resp.read().decode("utf-8"))

    def query(
        self,
        q: str = "*:*",
        fq: Optional[List[str]] = None,
        sort: Optional[str] = None,
        start: int = 0,
        rows: int = 20,
        facet_fields: Optional[List[str]] = None,
        facet_mincount: int = 1,
        def_type: str = "edismax",
        qf: str = "title^3.0 skills^2.5 company_name^1.5 description^1.0 requirements^1.0",
        fl: str = "*,score"
    ) -> Dict[str, Any]:
        """
        Executes an eDisMax full-text & faceted query against Apache Solr.
        """
        params = [
            ("q", q),
            ("wt", "json"),
            ("start", str(start)),
            ("rows", str(rows)),
            ("fl", fl),
            ("defType", def_type),
            ("qf", qf)
        ]

        if sort:
            params.append(("sort", sort))

        if fq:
            for filter_query in fq:
                params.append(("fq", filter_query))

        if facet_fields:
            params.append(("facet", "true"))
            params.append(("facet.mincount", str(facet_mincount)))
            for ff in facet_fields:
                params.append(("facet.field", ff))

        query_string = urllib.parse.urlencode(params)
        url = f"{self.select_url}?{query_string}"

        req = urllib.request.Request(url, headers={"User-Agent": "JobAggregatorSolrClient/1.0"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            return json.loads(resp.read().decode("utf-8"))


# Global singleton instance
_solr_client_instance: Optional[SolrClient] = None


def get_solr_client() -> SolrClient:
    global _solr_client_instance
    if _solr_client_instance is None:
        _solr_client_instance = SolrClient()
    return _solr_client_instance
