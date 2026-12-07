from django.apps import apps
from django.test.runner import DiscoverRunner


class ApplicationTestRunner(DiscoverRunner):
    """Discover installed app tests when the default command has no labels."""

    def build_suite(self, test_labels=None, **kwargs):
        if not test_labels:
            test_labels = [
                app_config.label
                for app_config in apps.get_app_configs()
                if app_config.name in {
                    "accounts",
                    "employees",
                    "operations",
                    "organisation",
                    "platform_ops",
                    "recruitment",
                }
            ]
        return super().build_suite(test_labels, **kwargs)
