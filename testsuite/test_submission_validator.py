import os
import sys
import unicodedata
import pytest
import yaml
from hepdata_validator import CONTROL_CHARACTERS, VALID_SCHEMA_VERSIONS, YamlLoader
from hepdata_validator.submission_file_validator import SubmissionFileValidator


####################################################
#                 Tests fixtures                   #
####################################################


@pytest.fixture(scope="module")
def data_path():
    base_dir = os.path.dirname(os.path.realpath(__file__))
    return os.path.join(base_dir, 'test_data')


@pytest.fixture(scope="module")
def validator_v0():
    return SubmissionFileValidator(schema_version='0.1.0')


@pytest.fixture(scope="module")
def validator_v1():
    return SubmissionFileValidator()


####################################################
#         SubmissionFileValidator V0 tests         #
####################################################


def test_valid_submission_yaml_v0(validator_v0, data_path):
    """
    Tests the SubmissionFileValidator V0 against a valid YAML
    """

    file = os.path.join(data_path, 'valid_submission_v0.yaml')

    with open(file, 'r') as submission:
        yaml_obj = yaml.load_all(submission, Loader=YamlLoader)
        is_valid = validator_v0.validate(file_path=file, data=yaml_obj)
        validator_v0.print_errors(file)

        assert is_valid is True


####################################################
#         SubmissionFileValidator V1 tests         #
####################################################


def test_valid_submission_yaml_v1(validator_v1, data_path):
    """
    Tests the SubmissionFileValidator V1 against a valid YAML
    """

    file = os.path.join(data_path, 'valid_submission.yaml')

    with open(file, 'r') as submission:
        yaml_obj = yaml.load_all(submission, Loader=YamlLoader)
        is_valid = validator_v1.validate(file_path=file, data=yaml_obj)
        validator_v1.print_errors(file)

        assert is_valid is True


def test_v0_valid_submission_yaml_v1(validator_v1, data_path):
    """
    Tests the SubmissionFileValidator V1 against a valid V0-schema YAML
    """

    file = os.path.join(data_path, 'valid_submission_v0.yaml')

    with open(file, 'r') as submission:
        yaml_obj = yaml.load_all(submission, Loader=YamlLoader)
        is_valid = validator_v1.validate(file_path=file, data=yaml_obj)
        validator_v1.print_errors(file)

        assert is_valid is False


def test_no_file_path_v1(validator_v1):
    """
    Tests the SubmissionFileValidator V1 against a non-existing file path
    """

    with pytest.raises(LookupError):
        validator_v1.validate(file_path=None)


def test_invalid_syntax_v1(validator_v1, data_path):
    """
    Tests the SubmissionFileValidator V1 against an invalid syntax YAML
    """

    file = os.path.join(data_path, 'invalid_syntax_submission.yaml')

    assert validator_v1.validate(file_path=file) is False
    assert validator_v1.has_errors(file) is True
    assert len(validator_v1.get_messages(file_name=file)) == 1

    validator_v1.print_errors(file)

    for msg in validator_v1.get_messages(file_name=file):
        assert msg.message.index("There was a problem parsing the file.") == 0


def test_clear_messages_v1(validator_v1):
    """
    Tests the SubmissionFileValidator V1 clear messages function
    """

    validator_v1.messages = {'non-empty'}
    validator_v1.clear_messages()

    assert len(validator_v1.get_messages()) == 0


def test_valid_submission_yaml_with_records_v1(validator_v1, data_path):
    """
    Tests the SubmissionFileValidator V1 against a valid YAML with records
    """

    file = os.path.join(data_path, 'valid_submission_with_associated_record.yaml')
    is_valid = validator_v1.validate(file_path=file)

    assert is_valid is True
    assert validator_v1.has_errors(file) is False


def test_valid_submission_yaml_with_empty_section_v1(validator_v1, data_path):
    """
    Tests the SubmissionFileValidator V1 against a valid YAML with empty section
    """

    file = os.path.join(data_path, 'valid_submission_empty.yaml')
    is_valid = validator_v1.validate(file_path=file)
    assert is_valid is True
    assert not validator_v1.has_errors(file)


def test_valid_submission_yaml_with_license_v1(validator_v1, data_path):
    """
    Tests the SubmissionFileValidator V1 against a valid YAML with license
    """

    file = os.path.join(data_path, 'valid_submission_license.yaml')
    is_valid = validator_v1.validate(file_path=file)
    assert is_valid is True
    assert not validator_v1.has_errors(file)


def test_invalid_submission_yaml_v1(validator_v1, data_path, capsys):
    """
    Tests the SubmissionFileValidator V1 against an invalid YAML
    """

    file = os.path.join(data_path, 'invalid_submission.yaml')
    is_valid = validator_v1.validate(file_path=file)
    validator_v1.print_errors(file)

    assert is_valid is False
    out, err = capsys.readouterr()
    lines = out.splitlines()
    assert len(lines) == 3
    assert lines[0].strip() == "error - 'values' is a required property in 'keywords[0]' (expected: {'type': 'object', 'properties': {'name': {'type': 'string', 'maxLength': 128, 'enum': ['cmenergies', 'observables', 'reactions', 'phrases']}, 'values': {'type': 'array', 'items': {'type': ['string', 'number'], 'maxLength': 128}}}, 'required': ['name', 'values'], 'additionalProperties': False})"
    assert lines[1].strip() == "error - Additional properties are not allowed ('value' was unexpected) in 'keywords[0]' (expected: {'type': 'object', 'properties': {'name': {'type': 'string', 'maxLength': 128, 'enum': ['cmenergies', 'observables', 'reactions', 'phrases']}, 'values': {'type': 'array', 'items': {'type': ['string', 'number'], 'maxLength': 128}}}, 'required': ['name', 'values'], 'additionalProperties': False})"
    assert lines[2].strip() == r"error - 12321 is not of type 'string' in 'data_file' (expected: {'type': 'string', 'pattern': '^.+\\.(yaml|json)(?![\\s\\S])', 'errorMessage': 'the file extension should be .yaml or .json'})"


def test_invalid_license_submission_yaml_v1(validator_v1, data_path, capsys):
    """
    Tests the SubmissionFileValidator V1 against an invalid YAML
    """

    file = os.path.join(data_path, 'invalid_submission_license.yaml')
    is_valid = validator_v1.validate(file_path=file)
    validator_v1.print_errors(file)

    assert is_valid is False
    out, err = capsys.readouterr()
    lines = out.splitlines()
    assert len(lines) == 3
    assert lines[0].strip() == "error - None is not of type 'string' in 'data_license.name' (expected: {'type': 'string', 'maxLength': 256})"
    assert lines[1].strip() == "error - None is not of type 'string' in 'data_license.url' (expected: {'type': 'string', 'maxLength': 256, 'format': 'uri'})"
    assert lines[2].strip() == "error - None is not of type 'string' in 'data_license.description' (expected: {'type': 'string'})"


def test_invalid_keyword_submission_yaml_v1(validator_v1, data_path, capsys):
    """
    Tests the SubmissionFileValidator V1 against an invalid YAML
    """

    file = os.path.join(data_path, 'invalid_submission_keyword.yaml')
    is_valid = validator_v1.validate(file_path=file)
    validator_v1.print_errors(file)

    assert is_valid is False
    out, err = capsys.readouterr()
    assert out.strip() == "error - 'abcdefghijklmnopqrstuvwxyzabcdefghijklmnopqrstuvwxyzabcdefghijklmnopqrstuvwxyzabcdefghijklmnopqrstuvwxyzabcdefghijklmnopqrstuvwxyzabcdefghijklmnopqrstuvwxyz' is too long in 'keywords[3].values[0]' (expected: {'type': ['string', 'number'], 'maxLength': 128})"


def test_invalid_duplicate_names_v1(validator_v1, data_path, capsys):
    """
    Tests the SubmissionFileValidator V1 against a file with duplicate
    table names and data files
    """

    file = os.path.join(data_path, 'invalid_submission_duplicates.yaml')
    is_valid = validator_v1.validate(file_path=file)
    validator_v1.print_errors(file)

    assert is_valid is False
    out, err = capsys.readouterr()
    assert out.strip() == """error - Duplicate table name: Table 2
	 error - Duplicate table data_file: data1.yaml"""


def test_invalid_parser_submission_yaml_v1(validator_v1, data_path, capsys):
    """
    Tests the SubmissionFileValidator V1 against an invalid parser YAML
    """

    file = os.path.join(data_path, 'invalid_parser_submission.yaml')
    is_valid = validator_v1.validate(file_path=file)
    validator_v1.print_errors(file)

    assert is_valid is False
    out, err = capsys.readouterr()
    assert out.strip().startswith(f"""error - while parsing a flow mapping
  in "{file}", line 6, column 5""")
    # message is different in libyaml and non-libyaml versions but this is in both
    assert "expected ',' or '}'" in out
    assert out.strip().endswith(f'in "{file}", line 7, column 3')


def test_io_error_submission_yaml_v1(validator_v1, data_path, capsys):
    """
    Tests the SubmissionFileValidator V1 against a non-found file
    """

    file = os.path.join(data_path, 'valid_submission.yaml')
    file = file[:-1]

    is_valid = validator_v1.validate(file_path=file)
    validator_v1.print_errors(file)

    assert is_valid is False
    out, err = capsys.readouterr()
    assert out.strip() == "error - [Errno 2] No such file or directory: '%s'" % file


def test_invalid_schema_version():
    with pytest.raises(ValueError) as excinfo:
        validator = SubmissionFileValidator(schema_version='0.9999.99')

    assert "Invalid schema version 0.9999.99" == str(excinfo.value)


def test_invalid_schema_file():
    # Fudge the schema versions constant so we can check the file check works
    VALID_SCHEMA_VERSIONS.append('0.9999.9999')
    try:
        with pytest.raises(ValueError) as excinfo:
            validator = SubmissionFileValidator(schema_version='0.9999.9999')

        assert "Invalid schema file" in str(excinfo.value)
    finally:
        VALID_SCHEMA_VERSIONS.pop()


def test_data_schema_submission_yaml_v1(validator_v1, data_path):
    """
    Tests the SubmissionFileValidator V1 against a valid YAML with a data_schema key
    """

    file = os.path.join(data_path, 'valid_submission_custom_remote.yaml')

    with open(file, 'r') as submission:
        yaml_obj = yaml.load_all(submission, Loader=YamlLoader)
        is_valid = validator_v1.validate(file_path=file, data=yaml_obj)
        assert is_valid is True
        assert not validator_v1.has_errors(file)


def test_invalid_cmenergies_submission_yaml_v1(validator_v1, data_path, capsys):
    """
    Tests the SubmissionFileValidator V1 against an invalid cmenergies value
    """

    file = os.path.join(data_path, 'invalid_cmenergies.yaml')

    with open(file, 'r') as submission:
        yaml_obj = yaml.load_all(submission, Loader=YamlLoader)
        is_valid = validator_v1.validate(file_path=file, data=yaml_obj)
        validator_v1.print_errors(file)

        assert is_valid is False
        out, err = capsys.readouterr()
        assert out.strip() == "error - Invalid value (in GeV) for cmenergies: '7000 GeV' in 'keywords[2].name.cmenergies' (expected: {'type': 'number or hyphen-separated range of numbers e.g. 1.7-4.7'})"


def test_check_for_duplicates(validator_v1):
    """
    Tests the check_for_duplicates method adds correct errors
    """
    validator_v1.check_for_duplicates('myfile1.yaml', ['a', 'b'], ['c', 'd'])
    assert not validator_v1.has_errors('myfile1.yaml')

    validator_v1.check_for_duplicates('myfile2.yaml', ['a', 'b', 'a'], ['c', 'd'])
    assert validator_v1.has_errors('myfile2.yaml')
    messages = validator_v1.get_messages('myfile2.yaml')
    assert len(messages) == 1
    assert messages[0].message == 'Duplicate table name: a'

    validator_v1.check_for_duplicates('myfile3.yaml', ['a', 'b', 'a', 'a', 'b'], ['c', 'd', 'd'])
    assert validator_v1.has_errors('myfile3.yaml')
    messages = validator_v1.get_messages('myfile3.yaml')
    assert len(messages) == 3
    assert messages[0].message == 'Duplicate table name: a'
    assert messages[1].message == 'Duplicate table name: b'
    assert messages[2].message == 'Duplicate table data_file: d'


def test_submission_with_no_data_tables(validator_v0, validator_v1, data_path, capsys):
    file = os.path.join(data_path, 'valid_file.yaml')
    with open(file, 'r') as submission:
        yaml_obj = yaml.load_all(submission, Loader=YamlLoader)
        is_valid = validator_v1.validate(file_path=file, data=yaml_obj)
        validator_v1.print_errors(file)

        assert is_valid is False
        out, err = capsys.readouterr()
        assert out.strip() == "error - There should be at least one document matching the submission schema."

        is_valid_v0 = validator_v0.validate(file_path=file, data=yaml_obj)
        assert is_valid_v0


def test_related_submissions(validator_v1, data_path, capsys):
    """
        Tests all related submission files at once
        against their expected errors.
    """
    test_folder = "/TestRelatedSubmissions/"
    yaml_files = [
        {
            "file": "valid_submission_related.yaml",
            "errors": None
        },
        {
            "file": "invalid_submission_recid.yaml",
            "errors": [
                "'a' is not of type 'integer'",
                "'b' is not of type 'integer'",
                "0 is less than the minimum of 1",
                "has non-unique elements in 'related_to_hepdata_records'"
        ]},
        {
            "file": "invalid_submission_doi.yaml",
            "errors": [
                "1 is not of type 'string'",
                "'10.17182/hepdata.1' does not match",
                "'10.17182/hepdata.1.v1' does not match",
                "'10.17182/hepdata.1.v1/' does not match",
                "'10.17182/hepdata.1.v1/a2' does not match",
                "has non-unique elements in 'related_to_table_dois'"
        ]}]

    for yfile in yaml_files:
        file_path = "".join((data_path, test_folder, yfile['file']))
        file = os.path.join(file_path)
        with open(file, 'r') as submission:
            yaml_obj = yaml.load_all(submission, Loader=YamlLoader)
            is_valid = validator_v1.validate(file_path=file, data=yaml_obj)
            validator_v1.print_errors(file)
            out, err = capsys.readouterr()
            
            # Split off the data before the text
            error_list = out.strip().split("error -")[1:]

            if yfile["errors"]:
                assert is_valid is False
                # Should be the same amount of errors as expected
                assert len(error_list) == len(yfile["errors"])
                # Then check against the expected errors
                for error in error_list:
                    assert any(yerrors in error for yerrors in yfile['errors'])
            else:
                # If there is no expected error, then it should be valid
                assert is_valid


def _table_doc(data_file):
    return {"name": "Table 1", "description": "A table", "keywords": [], "data_file": data_file}


@pytest.mark.parametrize("data_file", ["data1.yaml", "data1.json", "._data9.yaml", "table.1.yaml"])
def test_data_file_extension_valid_v1(validator_v1, data_file):
    """
    Tests that the extensions .yaml and .json are accepted for the data_file
    """

    file = 'submission_{}.yaml'.format(data_file)
    docs = [{"comment": "General information"}, _table_doc(data_file)]

    assert validator_v1.validate(file_path=file, data=docs) is True


@pytest.mark.parametrize("data_file", ["data1.yalm", "data1.yml", "data1", "data1.yaml.gz", "data1.txt", ".yaml",
                                       "data1.yaml\n", "data1.json\n"])
def test_data_file_extension_invalid_v1(validator_v1, data_file):
    """
    Tests that other extensions than .yaml and .json are not accepted for the data_file, as the
    file would be left out when preparing the files for the conversion. A final newline is not
    ignored, although "$" would match before it with the "re" module that is used for the pattern.
    """

    file = 'submission_{}.yaml'.format(data_file)
    docs = [{"comment": "General information"}, _table_doc(data_file)]

    assert validator_v1.validate(file_path=file, data=docs) is False
    messages = validator_v1.get_messages(file)
    assert len(messages) == 1
    assert messages[0].message == "{!r}: the file extension should be .yaml or .json in 'data_file'".format(data_file)


def _submission_with_descriptions(*descriptions):
    for i, description in enumerate(descriptions, 1):
        yield {
            "name": f"Table {i}",
            "description": description,
            "keywords": [],
            "data_file": f"data{i}.yaml",
        }


def test_control_characters_v1(validator_v1, capsys):
    """
    Tests the SubmissionFileValidator V1 against control characters, with one error per string
    """
    file = 'control_characters.yaml'
    docs = [{"comment": "a" * 50 + "\x07bs{V_{tq}}" + "b" * 50},
            *_submission_with_descriptions("$c\x08ar{c}$ and $b\x08ar{b}$", "line\r\n\tanother line é")]
    is_valid = validator_v1.validate(file_path=file, data=docs)
    validator_v1.print_errors(file)

    assert not is_valid
    out, err = capsys.readouterr()
    lines = [line.strip() for line in out.splitlines()]
    message = "error - Control character %r is not allowed, check that backslashes are escaped: %r in '%s'"
    assert lines == [
        message % ("\x07", "a" * 20 + "\x07bs{V_{tq}}" + "b" * 10, "comment"),
        message % ("\x08", "$c\x08ar{c}$ and $b\x08ar{b}$"[:23], "description"),
    ]


def test_control_characters_v0(validator_v0):
    """
    Tests that old submissions are not checked for control characters
    """
    docs = list(_submission_with_descriptions("$c\x08ar{c}$"))
    assert validator_v0.validate(file_path='control_characters.yaml', data=docs)


def test_control_characters_pattern():
    """
    Tests that the pattern matches all control characters except for tab, newline and carriage return
    """
    matched = {c for c in map(chr, range(sys.maxunicode + 1)) if CONTROL_CHARACTERS.match(c)}
    control = {c for c in map(chr, range(sys.maxunicode + 1)) if unicodedata.category(c) == 'Cc'}
    assert matched == control - set('\t\n\r')


@pytest.mark.parametrize(
    "location",
    [
        "https://atlas.web.cern.ch/Atlas/GROUPS/PHYSICS/PAPERS/STDM-2020-01",
        "http://example.com/resource",
        "script.py",
        "local file with spaces.pdf",
    ],
)
def test_additional_resources_location_valid_v1(validator_v1, location):
    file = f"submission_loc_{location}.yaml"
    docs = [
        {"additional_resources": [{"description": "resource", "location": location}]},
        _table_doc("data1.yaml"),
    ]
    assert validator_v1.validate(file_path=file, data=docs) is True


@pytest.mark.parametrize(
    "location",
    [
        "https://atlas.web.cern.ch/Atlas/GROUPS/PHYSICS/PAPERS/STDM-2020-01 :2024",
        "http://example.com/invalid path",
    ],
)
def test_additional_resources_location_invalid_uri_v1(validator_v1, location):
    file = f"submission_bad_loc_{location}.yaml"
    docs = [
        {"additional_resources": [{"description": "resource", "location": location}]},
        _table_doc("data1.yaml"),
    ]
    assert validator_v1.validate(file_path=file, data=docs) is False
    messages = validator_v1.get_messages(file)
    assert len(messages) == 1
    assert "is not a 'uri'" in messages[0].message


def test_license_and_data_schema_invalid_uri_v1(validator_v1):
    file = "submission_bad_uris.yaml"
    table = _table_doc("data1.yaml")
    table["data_schema"] = "https://example.com/bad schema.json"
    table["data_license"] = {"name": "CC0", "url": "not a valid uri"}
    table["additional_resources"] = [
        {
            "description": "web page",
            "location": "https://example.com/ok",
            "license": {"name": "CC0", "url": "https://example.com/bad license"},
        }
    ]
    docs = [{"comment": "General information"}, table]
    assert validator_v1.validate(file_path=file, data=docs) is False
    messages = [m.message for m in validator_v1.get_messages(file)]
    assert len(messages) == 3
    assert any("in 'data_schema'" in m and "is not a 'uri'" in m for m in messages)
    assert any("in 'data_license.url'" in m and "is not a 'uri'" in m for m in messages)
    assert any("in 'additional_resources[0].license.url'" in m and "is not a 'uri'" in m for m in messages)
