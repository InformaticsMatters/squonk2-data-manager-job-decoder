import yaml
from pathlib import Path

import pytest

pytestmark = pytest.mark.unit

from decoder import decoder

_BAD_EXAMPLES = Path("example-definitions/bad")


def test_good_example_definitions():
    for example_definition in Path("example-definitions/good").glob("*.yaml"):
        with open(example_definition, "r", encoding="utf-8") as example_file:
            error = decoder.validate_job_schema(yaml.safe_load(example_file))
            assert error is None, example_definition


def test_bad_example_definitions():
    examples = sorted(_BAD_EXAMPLES.glob("*.yaml"))
    assert examples, f"No YAML examples found in {_BAD_EXAMPLES}"

    for example_definition in examples:
        with open(example_definition, "r", encoding="utf-8") as example_file:
            error = decoder.validate_job_schema(yaml.safe_load(example_file))
            assert error is not None, example_definition


@pytest.mark.parametrize(
    "filename, key_path",
    [
        ("unknown-top-level-key.yaml", ("repository-url",)),
        ("unknown-job-key.yaml", ("jobs", "a-job", "options")),
        ("unknown-image-key.yaml", ("jobs", "demo", "image", "pull-policy")),
        ("unknown-job-variables-key.yaml", ("jobs", "demo", "variables", "option")),
        (
            "unknown-job-option-property-key.yaml",
            ("jobs", "demo", "variables", "options", "properties", "text", "choices"),
        ),
        ("unknown-test-key.yaml", ("jobs", "demo", "tests", "smoke", "timeout")),
        (
            "unknown-test-checks-output-key.yaml",
            ("jobs", "demo", "tests", "smoke", "checks", "outputs", 0, "exists"),
        ),
    ],
)
def test_bad_example_is_valid_without_unexpected_key(filename, key_path):
    with (_BAD_EXAMPLES / filename).open(encoding="utf-8") as example_file:
        definition = yaml.safe_load(example_file)

    # Removing only the unexpected key must leave an otherwise valid definition.
    parent = definition
    for key in key_path[:-1]:
        parent = parent[key]
    del parent[key_path[-1]]

    assert decoder.validate_job_schema(definition) is None
