from django.db import transaction
from rest_framework import viewsets, filters as rf_filters
from django_filters import rest_framework as django_filters
from rest_framework.decorators import action
from rest_framework.response import Response

from multimedia.api.tatib import serializers, filters
from multimedia.app_settings import activity
from multimedia.app_settings.models import ActivityAction, ActivityObjectType
from multimedia.tatib import models


class TataIbadahViewSet(activity.ActivityLoggedViewSetMixin, viewsets.ModelViewSet):
    queryset = models.TataIbadah.objects.all()
    serializer_class = serializers.TataIbadahSerializer
    filterset_class = filters.TataIbadahFilterSet
    activity_object_type = ActivityObjectType.SERVICE
    activity_label_fn = staticmethod(activity.label_service)


class TataIbadahItemViewSet(activity.ActivityLoggedViewSetMixin, viewsets.ModelViewSet):
    queryset = models.TataIbadahItem.objects.all()
    serializer_class = serializers.TataIbadahItemSerializer
    filter_backends = [django_filters.DjangoFilterBackend, rf_filters.OrderingFilter]
    ordering_fields = ['tatib', 'order_number']
    filterset_class = filters.TataIbadahItemFilterSet
    activity_object_type = ActivityObjectType.SERVICE_ENTRY
    activity_label_fn = staticmethod(activity.label_legacy_item)

    @action(methods=['POST'], detail=False, url_name='reorder')
    def reorder(self, request):
        serializer = serializers.TataIbadahReorderSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        with transaction.atomic():
            changed_services = {}
            for item in serializer.validated_data['items']:
                bookmark_item = models.TataIbadahItem.objects.select_related('tatib').get(
                    id=item['item'].id)
                if bookmark_item.order_number != item['order_number']:
                    bookmark_item.order_number = item['order_number']
                    bookmark_item.save()
                    changed_services[bookmark_item.tatib_id] = bookmark_item.tatib
            for service in changed_services.values():
                activity.log_activity(
                    request,
                    object_type=ActivityObjectType.SERVICE,
                    action=ActivityAction.EDIT,
                    object_id=service.pk,
                    object_label=activity.label_service(service),
                )
        return Response(serializer.data)
