"""Test object creator methods."""

import os

from django.contrib.contenttypes.models import ContentType
from nautobot.dcim.models import Device
from nautobot.extras.models import Tag
from nautobot.ipam.models import IPAddress

from nautobot_design_builder.design import Environment
from nautobot_design_builder.errors import DesignImplementationError
from nautobot_design_builder.testing import BuilderTestCase


class TestGeneralDesigns(BuilderTestCase):
    """Designs that should work with all versions of Nautobot."""

    data_dir = os.path.join(os.path.dirname(__file__), "testdata")

    def test_tag_for_another_content_type(self):
        """Reject the entire tag list if a tag is unavailable for an IP address."""
        allowed = Tag.objects.create(name="Address tag")
        allowed.content_types.add(ContentType.objects.get_for_model(IPAddress))
        restricted = Tag.objects.create(name="Device tag")
        restricted.content_types.add(ContentType.objects.get_for_model(Device))
        design = {
            "prefixes": [{"prefix": "192.0.2.0/24", "status__name": "Active"}],
            "ip_addresses": [
                {
                    "address": "192.0.2.1/24",
                    "status__name": "Active",
                    "tags": [{"!get:name": allowed.name}, {"!get:name": restricted.name}],
                }
            ],
        }

        with self.assertRaisesRegex(DesignImplementationError, r"Device tag.*ipam\.ipaddress"):
            Environment().implement_design(design, commit=True)
        self.assertFalse(IPAddress.objects.filter(address="192.0.2.1/24", tags__isnull=False).exists())
