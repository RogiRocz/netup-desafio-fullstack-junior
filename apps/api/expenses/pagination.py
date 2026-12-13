from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response


class StandardMetaPagination(PageNumberPagination):
    """Generic pagination returning structured metadata and items."""

    page_size = 20
    page_size_query_param = "items_per_page"
    max_page_size = 100

    def get_paginated_response(self, data):
        assert self.page is not None
        assert self.request is not None
        return Response(
            {
                "meta": {
                    "total_items": self.page.paginator.count,
                    "total_pages": self.page.paginator.num_pages,
                    "items_per_page": self.get_page_size(self.request),
                    "page": self.page.number,
                },
                "results": data,
            }
        )

    def get_paginated_response_schema(self, schema):
        return {
            "type": "object",
            "required": ["meta", "results"],
            "properties": {
                "meta": {
                    "type": "object",
                    "properties": {
                        "total_items": {"type": "integer", "example": 42},
                        "total_pages": {"type": "integer", "example": 3},
                        "items_per_page": {"type": "integer", "example": 20},
                        "page": {"type": "integer", "example": 1},
                    },
                },
                "results": schema,
            },
        }
