# Thin wrapper around Django's MySQL backend to tweak a couple of details
from django.db.backends.mysql import base


class DatabaseFeatures(base.DatabaseFeatures):
    # Don't ask for returned rows on bulk inserts — causes compatibility headaches
    can_return_rows_from_bulk_inserts = False
    can_return_columns_from_insert = False


class DatabaseWrapper(base.DatabaseWrapper):
    features_class = DatabaseFeatures

    def get_database_version(self):
        # Tell Django we're running MariaDB 10.5, matching our real server
        # Django asks the backend for a version to pick feature flags;
        # we hardcode 10.5 so nothing unexpected gets enabled or disabled.
        return (10, 5, 0)
