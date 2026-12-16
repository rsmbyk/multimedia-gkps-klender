from rest_framework import viewsets

from multimedia.api.songs import serializers, filters
from multimedia.app_settings import activity
from multimedia.app_settings.models import ActivityObjectType
from multimedia.songs import models


class BookViewSet(activity.ActivityLoggedViewSetMixin, viewsets.ModelViewSet):
    serializer_class = serializers.BookSerializer
    activity_object_type = ActivityObjectType.SONGBOOK
    activity_label_fn = staticmethod(activity.label_songbook)

    def get_queryset(self):
        return models.Book.objects.active()


class SongViewSet(activity.ActivityLoggedViewSetMixin, viewsets.ModelViewSet):
    serializer_class = serializers.SongSerializer
    filterset_class = filters.SongFilterSet
    activity_object_type = ActivityObjectType.SONG
    activity_label_fn = staticmethod(activity.label_song)

    def get_queryset(self):
        return models.Song.objects.active().filter(book__is_deleted=False)


class VerseViewSet(activity.ActivityLoggedViewSetMixin, viewsets.ModelViewSet):
    serializer_class = serializers.VerseSerializer
    filterset_class = filters.VerseFilterSet
    activity_object_type = ActivityObjectType.SONG_VERSE
    activity_label_fn = staticmethod(activity.label_song_verse)

    def get_queryset(self):
        return models.Verse.objects.active().filter(
            song__is_deleted=False, song__book__is_deleted=False)
