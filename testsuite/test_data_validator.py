import os
import pytest
from hepdata_validator import VALID_SCHEMA_VERSIONS
from hepdata_validator.data_file_validator import DataFileValidator
from hepdata_validator.data_file_validator import UnsupportedDataSchemaException


####################################################
#                 Tests fixtures                   #
####################################################


@pytest.fixture(scope="module")
def data_path():
    base_dir = os.path.dirname(os.path.realpath(__file__))
    return os.path.join(base_dir, 'test_data')


@pytest.fixture(scope="module")
def validator_v0():
    return DataFileValidator(schema_version='0.1.0')


@pytest.fixture(scope="module")
def validator_v1():
    return DataFileValidator()


####################################################
#            DataFileValidator V0 tests            #
####################################################


def test_valid_yaml_file_v0(validator_v0, data_path):
    """
    Tests the DataFileValidator V0 against a valid YAML
    """

    assert validator_v0.default_schema_file.endswith(os.path.join('schemas', '0.1.0', 'data_schema.json'))

    file = os.path.join(data_path, 'valid_file.yaml')
    is_valid = validator_v0.validate(file_path=file)
    validator_v0.print_errors(file)

    assert is_valid is True


def test_valid_json_file_v0(validator_v0, data_path):
    """
    Tests the DataFileValidator V0 against a valid JSON
    """

    assert validator_v0.default_schema_file.endswith(os.path.join('schemas', '0.1.0', 'data_schema.json'))

    file = os.path.join(data_path, 'valid_file.json')
    is_valid = validator_v0.validate(file_path=file)
    validator_v0.print_errors(file)

    assert is_valid is True


####################################################
#            DataFileValidator V1 tests            #
####################################################


def test_no_file_path_v1(validator_v1):
    """
    Tests the DataFileValidator V1 against a non-existing file path
    """

    with pytest.raises(LookupError):
        validator_v1.validate(file_path=None)


def test_valid_yaml_file_v1(validator_v1, data_path):
    """
    Tests the DataFileValidator V1 against a valid YAML
    """

    file = os.path.join(data_path, 'valid_file.yaml')
    is_valid = validator_v1.validate(file_path=file)

    assert is_valid is True
    assert not validator_v1.has_errors(file)


def test_invalid_yaml_file_v1(validator_v1, data_path, capsys):
    """
    Tests the DataFileValidator V1 against an invalid YAML
    """

    file = os.path.join(data_path, 'invalid_file.yaml')
    is_valid = validator_v1.validate(file_path=file)
    validator_v1.print_errors(file)

    assert is_valid is False
    out, err = capsys.readouterr()
    lines = out.splitlines()
    assert lines[0].strip() == "error - 0.443 is not of type 'string' in 'dependent_variables[0].values[1].errors[0].label' (expected: {'type': 'string'})"
    assert lines[1].strip() == "error - Invalid error value 2.300e-003f: value must be a number (possibly ending in %) in 'dependent_variables.values[1].errors[2].symerror'"
    assert lines[2].strip() == "error - asymerror plus and minus cannot both be empty in 'dependent_variables.values[1].errors[3].asymerror'"
    assert lines[3].strip() == "error - symerror cannot be empty in 'dependent_variables.values[1].errors[4].symerror'"
    assert lines[4].strip() == "error - Inconsistent length of 'values' list: independent_variables [1], dependent_variables [2]"


def test_empty_yaml_file_v1(validator_v1, data_path, capsys):
    """
    Tests the DataFileValidator V1 against an empty file
    """

    file = os.path.join(data_path, 'empty_file.yaml')
    is_valid = validator_v1.validate(file_path=file)
    validator_v1.print_errors(file)

    assert is_valid is False
    out, err = capsys.readouterr()
    assert out.strip() == "error - No data found in file."


def test_valid_yaml_file_with_percent_uncertainty_v1(validator_v1, data_path):
    """
    Tests the DataFileValidator V1 against a valid YAML with percentage uncertainties
    """

    file = os.path.join(data_path, 'valid_data_with_percent.yaml')
    is_valid = validator_v1.validate(file_path=file)
    validator_v1.print_errors(file)

    assert is_valid is True
    assert not validator_v1.has_errors(file)


def test_valid_json_file_v1(validator_v1, data_path):
    """
    Tests the DataFileValidator V1 against a valid JSON
    """

    file = os.path.join(data_path, 'valid_file.json')
    is_valid = validator_v1.validate(file_path=file)

    assert is_valid is True
    assert not validator_v1.has_errors(file)


def test_invalid_json_file_v1(validator_v1, data_path, capsys):
    """
    Tests the DataFileValidator V1 against an invalid JSON
    """

    file = os.path.join(data_path, 'invalid_file.json')
    is_valid = validator_v1.validate(file_path=file)
    validator_v1.print_errors(file)

    assert is_valid is False
    out, err = capsys.readouterr()
    lines = out.splitlines()
    assert len(lines) == 3
    assert lines[0].strip() == "error - 'independent_variables' is a required property"
    assert lines[1].strip() == "error - 'dependent_variables' is a required property"
    assert lines[2].strip().startswith("error - Additional properties are not allowed")


def test_load_valid_custom_data_v1(validator_v1, data_path):
    """
    Tests the DataFileValidator V1 against a valid custom JSON
    """

    # This is actually one of the default schemas
    # but it allows testing of custom files in the default path
    validator_v1.load_custom_schema('data')

    assert 'data' in validator_v1.custom_data_schemas

    file = os.path.join(data_path, 'valid_file.json')
    is_valid = validator_v1.validate(file_path=file)

    assert is_valid is True
    assert not validator_v1.has_errors(file)


def test_load_valid_custom_data_and_path_v1(validator_v1, data_path):
    """
    Tests the DataFileValidator V1 against a valid custom YAML
    """

    custom_schema_path = os.path.join(data_path, 'custom_data_schema.json')
    validator_v1.load_custom_schema('different', custom_schema_path)

    assert 'different' in validator_v1.custom_data_schemas

    file = os.path.join(data_path, 'valid_file_custom.yaml')
    is_valid = validator_v1.validate(file_path=file)

    assert is_valid is True
    assert not validator_v1.has_errors(file)


def test_load_valid_custom_remote_data_and_path_v1(validator_v1, data_path):
    """
    Tests the DataFileValidator V1 against a valid remotely-defined schema
    """

    remote_schema_path = os.path.join(data_path, 'custom_remote_data_schema.json')
    remote_schema_type = 'my_remote_schema'

    validator_v1.load_custom_schema(remote_schema_type, remote_schema_path)

    file = os.path.join(data_path, 'valid_file_custom_remote.json')
    is_valid = validator_v1.validate(file_path=file, file_type=remote_schema_type)

    assert is_valid is True
    assert not validator_v1.has_errors(file)


def test_validate_valid_custom_data_type(validator_v1, data_path):
    """
    Tests the validation of a custom file type, defined at validation time
    """

    file = os.path.join(data_path, 'valid_file_custom.yaml')
    is_valid = validator_v1.validate(file_path=file, file_type='different')

    assert is_valid is True
    assert not validator_v1.has_errors(file)


def test_validate_undefined_data_type(validator_v1, data_path):
    """
    Tests the DataFileValidator V1 validation of an unsupported schema
    """

    file_path = os.path.join(data_path, 'valid_file_custom.yaml')
    file_type = 'undefined'

    is_valid = validator_v1.validate(file_path=file_path, file_type=file_type)
    errors = validator_v1.get_messages(file_name=file_path)

    assert is_valid is False
    assert len(errors) == 1


def test_load_undefined_custom_schema_v1(validator_v1):
    """
    Tests the DataFileValidator V1 loading of an unsupported schema
    """

    validator_v1.custom_data_schemas = {}

    try:
        validator_v1.load_custom_schema('different')
    except UnsupportedDataSchemaException as udse:
        assert udse.message == "There is no schema defined for the 'different' data type."
        assert udse.message == udse.__unicode__()


def test_invalid_syntax_data_file_v1(validator_v1, data_path):
    """
    Tests the DataFileValidator V1 against an invalid syntax YAML
    """

    file = os.path.join(data_path, 'invalid_data_file.yaml')

    assert validator_v1.validate(file_path=file) is False
    assert validator_v1.has_errors(file) is True
    assert len(validator_v1.get_messages(file_name=file)) == 1

    for msg in validator_v1.get_messages(file_name=file):
        assert msg.message.index("There was a problem parsing the file.") == 0


def test_invalid_parser_yaml_file_v1(validator_v1, data_path, capsys):
    """
    Tests the DataFileValidator V1 against an invalid parser file
    """

    file = os.path.join(data_path, 'invalid_parser_file.yaml')
    is_valid = validator_v1.validate(file_path=file)
    validator_v1.print_errors(file)

    assert is_valid is False
    out, err = capsys.readouterr()
    assert out.strip().startswith(f"""error - There was a problem parsing the file.
while parsing a flow mapping
  in "{file}", line 9, column 9""")
    # message is different in libyaml and non-libyaml versions but this is in both
    assert "expected ',' or '}'" in out
    assert out.strip().endswith(f'in "{file}", line 10, column 5')


def test_io_error_yaml_file_v1(validator_v1, data_path, capsys):
    """
    Tests the DataFileValidator V1 against a non-found file
    """

    file = os.path.join(data_path, 'valid_file.yaml')
    file = file[:-1]

    is_valid = validator_v1.validate(file_path=file)
    validator_v1.print_errors(file)

    assert is_valid is False
    out, err = capsys.readouterr()
    assert out.strip() == f"error - There was a problem parsing the file.\n[Errno 2] No such file or directory: {file!r}"


def test_file_with_zero_uncertainty_v1(validator_v1, data_path, capsys):
    """
    Tests the DataFileValidator V1 against a file with zero uncertainties
    """
    file = os.path.join(data_path, 'file_with_zero_uncertainty.yaml')
    is_valid = validator_v1.validate(file_path=file)
    validator_v1.print_errors(file)

    assert is_valid is False
    out, err = capsys.readouterr()
    assert out.strip() == "error - Uncertainties should not all be zero in 'dependent_variables.values[1].errors'"


def test_file_with_zero_percent_v1(validator_v1, data_path, capsys):
    """
    Tests the DataFileValidator V1 against a file with zero percentage uncertainties
    """
    file = os.path.join(data_path, 'valid_data_with_zero_percent.yaml')
    is_valid = validator_v1.validate(file_path=file)
    validator_v1.print_errors(file)

    assert is_valid is False
    out, err = capsys.readouterr()
    assert out.strip() == "error - Uncertainties should not all be zero in 'dependent_variables.values[0].errors'"


def test_file_with_inconsistent_values_v1(validator_v1, data_path, capsys):
    """
    Tests the DataFileValidator V1 against a file with an inconsistent values list
    """
    file = os.path.join(data_path, 'file_with_inconsistent_values.yaml')
    is_valid = validator_v1.validate(file_path=file)
    validator_v1.print_errors(file)

    assert is_valid is False
    out, err = capsys.readouterr()
    assert out.strip() == "error - Inconsistent length of 'values' list: independent_variables [1], dependent_variables [2]"


def test_file_with_only_independent_variables_v1(validator_v1, data_path, capsys):
    """
    Tests the DataFileValidator V1 against a file with only independent variables
    Data file from https://www.hepdata.net/record/ins2624324?version=1&table=Binning%20Average
    """
    file = os.path.join(data_path, 'binning_average.yaml')
    is_valid = validator_v1.validate(file_path=file)
    validator_v1.print_errors(file)

    assert is_valid is False
    out, err = capsys.readouterr()
    assert out.strip() == "error - Case of only independent_variables but no dependent_variables is not supported: independent_variables [40, 40], dependent_variables []"


def test_file_with_invalid_independent_variables_v1(validator_v1, data_path, capsys):
    """
    Tests the DataFileValidator V1 against a file with invalid independent variables
    """
    file = os.path.join(data_path, 'invalid_independent_variables_file.yaml')
    is_valid = validator_v1.validate(file_path=file)
    validator_v1.print_errors(file)

    assert is_valid is False
    out, err = capsys.readouterr()
    lines = out.splitlines()
    assert len(lines) == 10
    assert lines[0].strip() == "error - {'low': 6000} is not valid under any of the given schemas in 'independent_variables[0].values[0]' (expected: {'oneOf': [{'type': 'object', 'properties': {'value': {'type': ['string', 'number']}}, 'required': ['value'], 'additionalProperties': False}, {'type': 'object', 'properties': {'value': {'type': 'number'}, 'low': {'type': 'number'}, 'high': {'type': 'number'}}, 'required': ['low', 'high'], 'additionalProperties': False}]})"
    assert lines[1].strip() == "error - {'high': 7000} is not valid under any of the given schemas in 'independent_variables[0].values[1]' (expected: {'oneOf': [{'type': 'object', 'properties': {'value': {'type': ['string', 'number']}}, 'required': ['value'], 'additionalProperties': False}, {'type': 'object', 'properties': {'value': {'type': 'number'}, 'low': {'type': 'number'}, 'high': {'type': 'number'}}, 'required': ['low', 'high'], 'additionalProperties': False}]})"
    assert lines[2].strip() == "error - {'high': '7.0.0', 'low': '2.0.0'} is not valid under any of the given schemas in 'independent_variables[0].values[2]' (expected: {'oneOf': [{'type': 'object', 'properties': {'value': {'type': ['string', 'number']}}, 'required': ['value'], 'additionalProperties': False}, {'type': 'object', 'properties': {'value': {'type': 'number'}, 'low': {'type': 'number'}, 'high': {'type': 'number'}}, 'required': ['low', 'high'], 'additionalProperties': False}]})"
    assert lines[3].strip() == "error - independent_variable 'value' must not be a string range (use 'low' and 'high' to represent a range): '800 - 1000' in 'independent_variables[0].values[3].value' (expected: {'type': 'number or string (not a range)'})"
    assert lines[4].strip() == "error - independent_variable 'value' must not be a string range (use 'low' and 'high' to represent a range): '-5.3--2' in 'independent_variables[0].values[4].value' (expected: {'type': 'number or string (not a range)'})"
    assert lines[5].strip() == "error - independent_variable 'value' must not be a string range (use 'low' and 'high' to represent a range): '+2.3E5 -  +5E12' in 'independent_variables[0].values[5].value' (expected: {'type': 'number or string (not a range)'})"
    assert lines[6].strip() == "error - independent_variable 'value' must not be a string range (use 'low' and 'high' to represent a range): '-1e-09 - -3.5e-08' in 'independent_variables[0].values[6].value' (expected: {'type': 'number or string (not a range)'})"
    assert lines[7].strip() == "error - independent_variable 'low' and 'high' must not both have infinite values: '-inf' and 'inf' in 'independent_variables[0].values[9]'"
    assert lines[8].strip() == "error - independent_variable must not have more than one underflow bin: (-inf, 0.0000e+00), (-inf, 1.0000e+00) in 'independent_variables[0].values[13]'"
    assert lines[9].strip() == "error - independent_variable must not have more than one overflow bin: (0.0000e+00, inf), (1.0000e+00, inf) in 'independent_variables[0].values[13]'"


def test_file_with_missing_dependent_values_v1(validator_v1, data_path, capsys):
    """
    Tests the DataFileValidator V1 against a file with missing dependent values
    """
    file = os.path.join(data_path, 'invalid_missing_values.yaml')
    is_valid = validator_v1.validate(file_path=file)
    validator_v1.print_errors(file)

    assert is_valid is False
    out, err = capsys.readouterr()
    assert out.strip() == "error - 'values' is a required property in 'dependent_variables[0]' (expected: {'type': 'object', 'properties': {'header': {'type': 'object', 'properties': {'name': {'type': 'string'}, 'units': {'type': 'string'}}, 'required': ['name'], 'additionalProperties': False}, 'qualifiers': {'type': 'array', 'items': {'type': 'object', 'properties': {'name': {'type': 'string'}, 'value': {'type': ['string', 'number']}, 'units': {'type': 'string'}}, 'required': ['name', 'value'], 'additionalProperties': False}}, 'values': {'type': 'array', 'items': {'type': 'object', 'properties': {'value': {'type': ['string', 'number']}, 'errors': {'type': 'array', 'items': {'type': 'object', 'properties': {'symerror': {'type': ['number', 'string']}, 'asymerror': {'type': 'object', 'properties': {'minus': {'type': ['number', 'string']}, 'plus': {'type': ['number', 'string']}}, 'required': ['minus', 'plus'], 'additionalProperties': False}, 'label': {'type': 'string'}}, 'oneOf': [{'required': ['symerror']}, {'required': ['asymerror']}], 'additionalProperties': False}}}, 'required': ['value'], 'additionalProperties': False}}}, 'required': ['header', 'values'], 'additionalProperties': False})"


def test_invalid_schema_version():
    """
    Tests the DataFileValidator creation with an invalid schema version
    """
    with pytest.raises(ValueError) as excinfo:
        validator = DataFileValidator(schema_version='0.9999.99')

    assert "Invalid schema version 0.9999.99" == str(excinfo.value)


def test_invalid_schema_file():
    """
    Tests the DataFileValidator creation with an invalid schema version
    Fudge the schema versions constant so we can check the file check works
    """
    VALID_SCHEMA_VERSIONS.append('0.9999.9999')
    try:
        with pytest.raises(ValueError) as excinfo:
            validator = DataFileValidator(schema_version='0.9999.9999')

        assert "Invalid schema file" in str(excinfo.value)
    finally:
        VALID_SCHEMA_VERSIONS.pop()


def _data_with_independent_values(values):
    return {
        "independent_variables": [{"header": {"name": "x"}, "values": values}],
        "dependent_variables": [
            {"header": {"name": "y"}, "values": [{"value": 1.0} for _ in values]}
        ],
    }


def test_independent_variable_low_not_greater_than_high_v1(validator_v1, capsys):
    """
    Tests the DataFileValidator V1 against bins with 'low' greater than 'high'
    """
    file = 'low_greater_than_high.yaml'
    values = [
        {"low": 0, "high": 1},
        {"low": 1, "high": 2, "value": 1.5},
        {"low": 3, "high": 2},
        {"low": 2, "high": 2},  # equal is fine
        {"low": 5, "high": 4, "value": 4.5},  # reported once, not also for the value
        {"low": 0, "high": float("inf")},
        {"low": float("inf"), "high": 6},
    ]
    is_valid = validator_v1.validate(file_path=file, data=_data_with_independent_values(values))
    validator_v1.print_errors(file)

    assert is_valid is False
    out, err = capsys.readouterr()
    lines = out.splitlines()
    assert len(lines) == 3
    assert lines[0].strip() == "error - independent_variable 'low' must not be greater than 'high': '3' and '2' in 'independent_variables[0].values[2]'"
    assert lines[1].strip() == "error - independent_variable 'low' must not be greater than 'high': '5' and '4' in 'independent_variables[0].values[4]'"
    assert lines[2].strip() == "error - independent_variable 'low' must not be greater than 'high': 'inf' and '6' in 'independent_variables[0].values[6]'"


def test_independent_variable_value_within_low_and_high_v1(validator_v1, capsys):
    """
    Tests the DataFileValidator V1 against bins with a 'value' outside of 'low' and 'high'
    """
    file = 'value_outside_bin.yaml'
    values = [
        {"low": 0, "high": 1, "value": 0.5},
        {"low": 0, "high": 1, "value": 0},  # edges are inside
        {"low": 0, "high": 1, "value": 1},
        {"low": 0, "high": 1, "value": 1.5},
        {"low": 0, "high": 1, "value": -0.1},
        {"low": float("-inf"), "high": 1, "value": -1000.0},  # inside of an underflow bin
        {"low": 1, "high": float("inf"), "value": 0.5},
    ]
    is_valid = validator_v1.validate(file_path=file, data=_data_with_independent_values(values))
    validator_v1.print_errors(file)

    assert is_valid is False
    out, err = capsys.readouterr()
    lines = out.splitlines()
    assert len(lines) == 3
    assert lines[0].strip() == "error - independent_variable 'value' must be between 'low' and 'high': '1.5' not in ['0', '1'] in 'independent_variables[0].values[3].value'"
    assert lines[1].strip() == "error - independent_variable 'value' must be between 'low' and 'high': '-0.1' not in ['0', '1'] in 'independent_variables[0].values[4].value'"
    assert lines[2].strip() == "error - independent_variable 'value' must be between 'low' and 'high': '0.5' not in ['1', 'inf'] in 'independent_variables[0].values[6].value'"


def test_independent_variable_valid_bins_v1(validator_v1):
    """
    Tests that the checks of 'low', 'high' and 'value' accept sensible bins
    """
    values = [
        {"low": 0, "high": 1, "value": 0.5},
        {"low": 1, "high": 2},
        {"value": 5},
        {"low": float("-inf"), "high": 0},
        {"low": 10, "high": float("inf"), "value": 12},
    ]
    assert validator_v1.validate(file_path='valid_bins.yaml', data=_data_with_independent_values(values)) is True


def test_independent_variable_large_integers_v1(validator_v1, capsys):
    """
    Tests that the edges and the value of a bin are compared exactly, also if an integer is not exactly
    represented by a float (2**53 + 1) or too large for one (10**400)
    """
    file = 'large_integers.yaml'
    values = [
        {"low": 9007199254740992, "high": 9007199254740993, "value": 9007199254740993},
        {"low": 9007199254740993, "high": 9007199254740992},
        {"low": 0, "high": 9007199254740992, "value": 9007199254740993},
        {"low": 0, "high": 10 ** 400, "value": 10 ** 399},
        {"low": 10 ** 400, "high": 10 ** 399},
        {"low": 0, "high": 10 ** 400, "value": 10 ** 401},
    ]
    is_valid = validator_v1.validate(file_path=file, data=_data_with_independent_values(values))
    validator_v1.print_errors(file)

    assert is_valid is False
    out, err = capsys.readouterr()
    lines = out.splitlines()
    assert len(lines) == 4
    assert lines[0].strip() == "error - independent_variable 'low' must not be greater than 'high': '9007199254740993' and '9007199254740992' in 'independent_variables[0].values[1]'"
    assert lines[1].strip() == "error - independent_variable 'value' must be between 'low' and 'high': '9007199254740993' not in ['0', '9007199254740992'] in 'independent_variables[0].values[2].value'"
    assert "'low' must not be greater than 'high'" in lines[2]
    assert lines[2].strip().endswith("in 'independent_variables[0].values[4]'")
    assert "'value' must be between 'low' and 'high'" in lines[3]
    assert lines[3].strip().endswith("in 'independent_variables[0].values[5].value'")


def test_control_characters_v1(validator_v1, tmp_path, capsys):
    """
    Tests the DataFileValidator V1 against LaTeX with unescaped backslashes in double quotes
    """
    file = str(tmp_path / 'control_characters.yaml')
    with open(file, 'w') as f:
        f.write(r"""
independent_variables:
- header: {name: "$m_{t\bar{t}}$", units: GeV}
  values:
  - {low: 0, high: 1}
dependent_variables:
- header: {name: '$m_{t\bar{t}}$'}
  qualifiers:
  - {name: "$\\eta$", value: "$\eta$"}
  values:
  - {value: 1, errors: [{symerror: 0.1, label: "$\frac{1}{2}$"}]}
""")
    is_valid = validator_v1.validate(file_path=file)
    validator_v1.print_errors(file)

    assert not is_valid
    out, err = capsys.readouterr()
    lines = [line.strip() for line in out.splitlines()]
    message = "error - Control character %r is not allowed, check that backslashes are escaped: %r in '%s'"
    assert lines == [
        message % ("\x08", "$m_{t\x08ar{t}}$", "independent_variables[0].header.name"),
        message % ("\x1b", "$\x1bta$", "dependent_variables[0].qualifiers[0].value"),
        message % ("\x0c", "$\x0crac{1}{2}$", "dependent_variables[0].values[0].errors[0].label"),
    ]


def test_control_characters_in_keys(validator_v1):
    """
    Tests that mapping keys are checked too, reported at the mapping that holds them
    """
    validator_v1.check_control_characters("file.yaml", {"extra": {"$t\bar{t}$": 1, "ok": "fine"}})
    messages = [m.message for m in validator_v1.get_messages("file.yaml")]
    assert messages == [
        "Control character '\\x08' is not allowed, check that backslashes are escaped: '$t\\x08ar{t}$' in 'extra'"
    ]


def test_control_characters_cyclic_alias(validator_v1, tmp_path):
    """
    Tests that a YAML alias to a list it is part of gives a validation error, not a RecursionError
    """
    file = str(tmp_path / 'cyclic.yaml')
    with open(file, 'w') as f:
        f.write("""
independent_variables:
- header: {name: x}
  values:
  - {value: 1}
dependent_variables:
- header: {name: y}
  qualifiers: &q
  - {name: q, value: *q}
  values:
  - {value: 1}
""")
    assert not validator_v1.validate(file_path=file)
    messages = [m.message for m in validator_v1.get_messages(file)]
    assert len(messages) == 1
    assert "in 'dependent_variables[0].qualifiers[0].value'" in messages[0]


@pytest.mark.parametrize(
    "error_entry,expected_raw,expected_path",
    [
        ({"symerror": "%"}, "%", "dependent_variables.values[0].errors[0].symerror"),
        ({"symerror": "%%%"}, "%%%", "dependent_variables.values[0].errors[0].symerror"),
        ({"symerror": "5%%"}, "5%%", "dependent_variables.values[0].errors[0].symerror"),
        ({"symerror": "1%2%"}, "1%2%", "dependent_variables.values[0].errors[0].symerror"),
        ({"symerror": "%5"}, "%5", "dependent_variables.values[0].errors[0].symerror"),
        ({"asymerror": {"plus": "%", "minus": 0.1}}, "%", "dependent_variables.values[0].errors[0].asymerror.plus"),
        ({"asymerror": {"plus": 0.1, "minus": "2%%"}}, "2%%", "dependent_variables.values[0].errors[0].asymerror.minus"),
    ],
)
def test_invalid_percent_errors_v1(error_entry, expected_raw, expected_path):
    """
    Tests that malformed '%' error values (bare '%', multiple '%', leading/internal '%') are rejected.
    """
    validator = DataFileValidator()
    data = {
        "independent_variables": [{"header": {"name": "x"}, "values": [{"value": 1.0}]}],
        "dependent_variables": [
            {"header": {"name": "y"}, "values": [{"value": 2.0, "errors": [error_entry]}]}
        ],
    }
    file_path = "invalid_percent_error.yaml"
    assert validator.validate(file_path=file_path, data=data) is False
    messages = validator.get_messages(file_path)
    assert len(messages) == 1
    assert (
        messages[0].message
        == f"Invalid error value {expected_raw}: value must be a number (possibly ending in %) in '{expected_path}'"
    )


def test_valid_single_trailing_percent_and_empty_asymerror_v1():
    """
    Tests that valid single trailing '%' errors and one-sided empty asymerrors remain accepted.
    """
    validator = DataFileValidator()
    data = {
        "independent_variables": [{"header": {"name": "x"}, "values": [{"value": 1.0}]}],
        "dependent_variables": [
            {
                "header": {"name": "y"},
                "values": [
                    {
                        "value": 2.0,
                        "errors": [
                            {"symerror": "5%"},
                            {"asymerror": {"plus": "2.5%", "minus": ""}},
                            {"asymerror": {"plus": "", "minus": "-1.5%"}},
                        ],
                    }
                ],
            }
        ],
    }
    assert validator.validate(file_path="valid_percent_error.yaml", data=data) is True
