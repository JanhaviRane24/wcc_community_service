from rest_framework import serializers
import re


def underscoreize_key(key):
    components = re.sub('([a-z0-9])([A-Z])', r'\1_\2', key).split('_')
    return '_'.join(x.lower() for x in components)


def underscoreize(data):
    if isinstance(data, list):
        return [underscoreize(item) for item in data]
    elif isinstance(data, dict):
        return {underscoreize_key(key): underscoreize(value) for key, value in data.items()}
    else:
        return data


def has_snake_case_key(data):
    if isinstance(data, list):
        return any(has_snake_case_key(item) for item in data)
    if isinstance(data, dict):
        return any(
            "_" in str(key) or has_snake_case_key(value)
            for key, value in data.items()
        )
    return False


class CamelCaseModelSerializer(serializers.ModelSerializer):
    def to_internal_value(self, data):
        underscore_data = underscoreize(data)
        return super().to_internal_value(underscore_data)
