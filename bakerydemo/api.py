from django.db.models import QuerySet
from wagtail.api.v2.views import PagesAPIViewSet
from wagtail.api.v2.router import WagtailAPIRouter
from wagtail.images.api.v2.views import ImagesAPIViewSet
from wagtail.documents.api.v2.views import DocumentsAPIViewSet

class BakeryPagesAPIViewSet(PagesAPIViewSet):
    """정렬 값이 같은 페이지는 번호순으로 내보낸다.

    새 판에서는 `order=-first_published_at` 처럼 같은 값이 있는 정렬에서 같은 값끼리의 순서가
    DB 마음대로 달라진다. 올리기 전 응답과 같게 같은 값끼리는 번호(id) 오름차순으로 고정한다.
    """

    def filter_queryset(self, queryset):
        queryset = super().filter_queryset(queryset)
        if isinstance(queryset, QuerySet):
            ordering = list(queryset.query.order_by)
            if ordering and "?" not in ordering and not {"id", "pk", "-id", "-pk"} & set(ordering):
                queryset = queryset.order_by(*ordering, "id")
        return queryset


# Create the router. "wagtailapi" is the URL namespace
api_router = WagtailAPIRouter('wagtailapi')

# Add the three endpoints using the "register_endpoint" method.
# The first parameter is the name of the endpoint (eg. pages, images). This
# is used in the URL of the endpoint
# The second parameter is the endpoint class that handles the requests
api_router.register_endpoint('pages', BakeryPagesAPIViewSet)
api_router.register_endpoint('images', ImagesAPIViewSet)
api_router.register_endpoint('documents', DocumentsAPIViewSet)
