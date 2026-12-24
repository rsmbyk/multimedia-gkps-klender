from rest_framework import viewsets
from rest_framework.exceptions import PermissionDenied

from multimedia.api.songs import serializers, filters
from multimedia.app_settings import activity
from multimedia.app_settings.models import ActivityObjectType
from multimedia.songs import models


def _refuse_hymn():
    # Spec 303: hymn-corpus writes through the API are refused for every
    # caller -- the reading page (owner lyric edit) is the only hymn
    # lyric path. Raised before save, so no row changes and the activity
    # mixin writes no log row (app-settings/R5 403 limb).
    raise PermissionDenied('Hymn books are read-only through the API.')


class BookViewSet(activity.ActivityLoggedViewSetMixin, viewsets.ModelViewSet):
    serializer_class = serializers.BookSerializer
    activity_object_type = ActivityObjectType.SONGBOOK
    activity_label_fn = staticmethod(activity.label_songbook)

    def get_queryset(self):
        return models.Book.objects.active()

    def perform_create(self, serializer):
        if serializer.validated_data.get('is_hymn_book'):
            _refuse_hymn()
        super().perform_create(serializer)

    def perform_update(self, serializer):
        instance = serializer.instance
        if instance.is_hymn_book or (
                serializer.validated_data.get('is_hymn_book', instance.is_hymn_book)
                != instance.is_hymn_book):
            _refuse_hymn()
        super().perform_update(serializer)

    def perform_destroy(self, instance):
        if instance.is_hymn_book:
            _refuse_hymn()
        super().perform_destroy(instance)


class SongViewSet(activity.ActivityLoggedViewSetMixin, viewsets.ModelViewSet):
    serializer_class = serializers.SongSerializer
    filterset_class = filters.SongFilterSet
    activity_object_type = ActivityObjectType.SONG
    activity_label_fn = staticmethod(activity.label_song)

    def get_queryset(self):
        return models.Song.objects.active().filter(book__is_deleted=False)

    def perform_create(self, serializer):
        if serializer.validated_data['book'].is_hymn_book:
            _refuse_hymn()
        super().perform_create(serializer)

    def perform_update(self, serializer):
        target_book = serializer.validated_data.get('book', serializer.instance.book)
        if serializer.instance.book.is_hymn_book or target_book.is_hymn_book:
            _refuse_hymn()
        super().perform_update(serializer)

    def perform_destroy(self, instance):
        if instance.book.is_hymn_book:
            _refuse_hymn()
        super().perform_destroy(instance)


class VerseViewSet(activity.ActivityLoggedViewSetMixin, viewsets.ModelViewSet):
    serializer_class = serializers.VerseSerializer
    filterset_class = filters.VerseFilterSet
    activity_object_type = ActivityObjectType.SONG_VERSE
    activity_label_fn = staticmethod(activity.label_song_verse)

    def get_queryset(self):
        return models.Verse.objects.active().filter(
            song__is_deleted=False, song__book__is_deleted=False)

    def perform_create(self, serializer):
        if serializer.validated_data['song'].book.is_hymn_book:
            _refuse_hymn()
        super().perform_create(serializer)

    def perform_update(self, serializer):
        target_song = serializer.validated_data.get('song', serializer.instance.song)
        if serializer.instance.song.book.is_hymn_book or target_song.book.is_hymn_book:
            _refuse_hymn()
        super().perform_update(serializer)

    def perform_destroy(self, instance):
        if instance.song.book.is_hymn_book:
            _refuse_hymn()
        super().perform_destroy(instance)
