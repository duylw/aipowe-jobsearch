from typing import Dict, Any, List, Optional
from app.core.solr import SolrClient, get_solr_client


class SolrRepository:
    """
    Repository Layer handling Apache Solr Inverted Index operations,
    eDisMax Full-Text Search, Multi-field Filtering, and Faceted Aggregations.
    """

    def __init__(self, client: Optional[SolrClient] = None):
        self.client = client or get_solr_client()

    def get_total_doc_count(self) -> int:
        """Returns total number of documents indexed in Solr."""
        res = self.client.query(q="*:*", rows=0, def_type="lucene")
        return res.get("response", {}).get("numFound", 0)

    @staticmethod
    def _normalize_doc(doc: Dict[str, Any]) -> Dict[str, Any]:
        """Unwraps single-element list values returned by Solr for scalar fields."""
        normalized = {}
        list_fields = {"skills", "skills_facet"}
        for k, v in doc.items():
            if k in list_fields:
                normalized[k] = v if isinstance(v, list) else ([v] if v is not None else [])
            else:
                if isinstance(v, list):
                    normalized[k] = v[0] if len(v) > 0 else None
                else:
                    normalized[k] = v
        return normalized

    def search_jobs(
        self,
        query: Optional[str] = None,
        filters: Optional[Dict[str, Any]] = None,
        sort: Optional[str] = None,
        page: int = 1,
        page_size: int = 20,
        include_facets: bool = True
    ) -> Dict[str, Any]:
        """
        Executes an eDisMax search with multi-field boosting and faceted filtering.
        """
        q = query.strip() if query and query.strip() else "*:*"
        fq_list: List[str] = ["is_active:true"]

        if filters:
            # Location filter (supports list, comma-separated, or single string)
            if filters.get("location"):
                loc = filters["location"]
                if isinstance(loc, str) and "," in loc:
                    loc = [x.strip() for x in loc.split(",") if x.strip()]
                if isinstance(loc, list):
                    loc_fq = " OR ".join([f'location_facet:"{l}"' for l in loc])
                    fq_list.append(f"({loc_fq})")
                else:
                    fq_list.append(f'location_facet:"{loc}"')

            # Skills filter (supports list or single string)
            if filters.get("skills"):
                skills = filters["skills"] if isinstance(filters["skills"], list) else [filters["skills"]]
                for sk in skills:
                    fq_list.append(f'skills_facet:"{sk}"')

            # Experience level filter (supports list, comma-separated, or single string)
            if filters.get("experience_level"):
                exp = filters["experience_level"]
                if isinstance(exp, str) and "," in exp:
                    exp = [x.strip() for x in exp.split(",") if x.strip()]
                if isinstance(exp, list):
                    exp_fq = " OR ".join([f'experience_level:"{e}"' for e in exp])
                    fq_list.append(f"({exp_fq})")
                else:
                    fq_list.append(f'experience_level:"{exp}"')

            # Category filter (supports list, comma-separated, or single string)
            if filters.get("category"):
                cat = filters["category"]
                if isinstance(cat, str) and "," in cat:
                    cat = [x.strip() for x in cat.split(",") if x.strip()]
                if isinstance(cat, list):
                    cat_fq = " OR ".join([f'category_facet:"{c}"' for c in cat])
                    fq_list.append(f"({cat_fq})")
                else:
                    fq_list.append(f'category_facet:"{cat}"')

            # Remote filter
            if filters.get("is_remote") is not None:
                is_rem = "true" if filters["is_remote"] else "false"
                fq_list.append(f"is_remote:{is_rem}")

            # Salary range filter
            min_sal = filters.get("min_salary")
            max_sal = filters.get("max_salary")
            if min_sal is not None and max_sal is not None:
                fq_list.append(f"min_salary:[* TO {max_sal}] AND max_salary:[{min_sal} TO *]")
            elif min_sal is not None:
                fq_list.append(f"max_salary:[{min_sal} TO *]")
            elif max_sal is not None:
                fq_list.append(f"min_salary:[* TO {max_sal}]")

        facet_fields = (
            ["location_facet", "skills_facet", "experience_level", "category_facet"]
            if include_facets
            else None
        )

        start = (page - 1) * page_size
        rows = page_size

        # Sorting strategy: Default to relevance score desc, then posted_at desc
        sort_expr = sort if sort else "score desc, posted_at desc"

        solr_response = self.client.query(
            q=q,
            fq=fq_list,
            sort=sort_expr,
            start=start,
            rows=rows,
            facet_fields=facet_fields,
            def_type="edismax",
            qf="title^3.5 skills^2.5 company_name^1.5 description^1.0 requirements^1.0"
        )

        resp_data = solr_response.get("response", {})
        total = resp_data.get("numFound", 0)
        raw_docs = resp_data.get("docs", [])
        docs = [self._normalize_doc(d) for d in raw_docs]

        # Parse Facets into clean dictionary mapping
        facets_parsed: Dict[str, Dict[str, int]] = {}
        if include_facets:
            raw_facets = solr_response.get("facet_counts", {}).get("facet_fields", {})
            for field_name, count_list in raw_facets.items():
                facets_parsed[field_name] = {}
                # Solr returns facets as a flat list: ["value1", count1, "value2", count2]
                for i in range(0, len(count_list), 2):
                    val = count_list[i]
                    cnt = count_list[i + 1]
                    if cnt > 0:
                        facets_parsed[field_name][val] = cnt

        return {
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": (total + page_size - 1) // page_size if total > 0 else 0,
            "docs": docs,
            "facets": facets_parsed
        }

    def get_faceted_aggregation(self, facet_fields: Optional[List[str]] = None) -> Dict[str, Dict[str, int]]:
        """Returns faceted aggregation counts across the entire index."""
        fields = facet_fields or ["location_facet", "skills_facet", "experience_level", "category_facet"]
        res = self.client.query(q="*:*", rows=0, facet_fields=fields, def_type="lucene")
        raw_facets = res.get("facet_counts", {}).get("facet_fields", {})
        
        parsed: Dict[str, Dict[str, int]] = {}
        for f, count_list in raw_facets.items():
            parsed[f] = {}
            for i in range(0, len(count_list), 2):
                val = count_list[i]
                cnt = count_list[i + 1]
                if cnt > 0:
                    parsed[f][val] = cnt
        return parsed

    def get_suggestions(self, prefix: str, limit: int = 5) -> List[str]:
        """Provides auto-complete title suggestions based on keyword prefix."""
        clean_prefix = prefix.strip().lower().replace('"', '\\"')
        res = self.client.query(
            q=f"title:{clean_prefix}*",
            rows=limit,
            fl="title",
            def_type="lucene"
        )
        docs = res.get("response", {}).get("docs", [])
        results = []
        for d in docs:
            if "title" in d:
                t = d["title"][0] if isinstance(d["title"], list) else d["title"]
                if t and t not in results:
                    results.append(t)
        return results
