"""Filter tests."""

from django.http import QueryDict
from nautobot.apps.testing import TestCase

from nautobot_design_builder.filters import ChangeRecordFilterSet
from nautobot_design_builder.models import ChangeRecord, ChangeSet
from nautobot_design_builder.tests.util import create_test_view_data


class TestChangeRecordFilterSet(TestCase):
    """Test ChangeRecordFilterSet filtering."""

    @classmethod
    def setUpTestData(cls):
        create_test_view_data()

    def test_change_set_filter_uses_pk(self):
        filterset = ChangeRecordFilterSet()
        self.assertEqual(filterset.filters["change_set"].field.to_field_name, "pk")

    def test_filter_by_change_set(self):
        change_set = ChangeSet.objects.first()
        expected = list(ChangeRecord.objects.filter(change_set=change_set))
        self.assertTrue(expected)
        filterset = ChangeRecordFilterSet(
            queryset=ChangeRecord.objects.all(),
            data=QueryDict(f"change_set={change_set.pk}"),
        )
        self.assertTrue(filterset.is_valid(), filterset.errors)
        self.assertEqual(list(filterset.qs), expected)

    def test_filter_by_change_set_invalid_value(self):
        filterset = ChangeRecordFilterSet(
            queryset=ChangeRecord.objects.all(),
            data=QueryDict("change_set=not-a-uuid"),
        )
        self.assertFalse(filterset.is_valid())
